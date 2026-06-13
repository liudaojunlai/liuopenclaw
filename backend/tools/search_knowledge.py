from pathlib import Path
import json
from typing import Optional

from langchain_core.tools import tool

from config import BASE_DIR

KNOWLEDGE_DIR = BASE_DIR / "knowledge"
STORAGE_DIR = BASE_DIR / "storage"
INDEX_META_PATH = STORAGE_DIR / "index_meta.json"

_retriever = None


def _get_indexed_files() -> dict:
    """获取已索引文件的修改时间记录。"""
    if INDEX_META_PATH.exists():
        return json.loads(INDEX_META_PATH.read_text())
    return {}


def _save_indexed_files(meta: dict):
    INDEX_META_PATH.parent.mkdir(parents=True, exist_ok=True)
    INDEX_META_PATH.write_text(json.dumps(meta))


def _needs_reindex() -> bool:
    """检查是否有新文件或文件被修改。"""
    if not KNOWLEDGE_DIR.exists():
        return False
    meta = _get_indexed_files()
    for f in KNOWLEDGE_DIR.rglob("*"):
        if not f.is_file():
            continue
        key = str(f.relative_to(KNOWLEDGE_DIR))
        mtime = str(f.stat().st_mtime)
        if key not in meta or meta[key] != mtime:
            return True
    return False


def _build_index(force: bool = False):
    """构建或加载混合检索索引。支持增量检测。"""
    global _retriever
    from langchain_community.vectorstores import FAISS
    from langchain_community.retrievers import BM25Retriever
    from langchain.retrievers import EnsembleRetriever
    from langchain_openai import OpenAIEmbeddings
    from langchain_community.document_loaders import (
        DirectoryLoader, TextLoader,
    )
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    from config import settings

    if not KNOWLEDGE_DIR.exists() or not any(KNOWLEDGE_DIR.iterdir()):
        return None

    faiss_path = STORAGE_DIR / "faiss_index"
    embeddings = OpenAIEmbeddings(
        model=settings.embedding_model,
        openai_api_key=settings.embedding_api_key,
        openai_api_base=settings.embedding_base_url,
    )

    # 如果索引存在且不需要重建，直接加载
    if not force and faiss_path.exists() and (faiss_path / "index.faiss").exists() and not _needs_reindex():
        vector_store = FAISS.load_local(str(faiss_path), embeddings, allow_dangerous_deserialization=True)
    else:
        # 全量重建
        loader = DirectoryLoader(
            str(KNOWLEDGE_DIR),
            glob="**/*.*",
            loader_cls=TextLoader,
            loader_kwargs={"encoding": "utf-8"},
            silent_errors=True,
        )
        docs = loader.load()
        if not docs:
            return None

        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        chunks = splitter.split_documents(docs)

        vector_store = FAISS.from_documents(chunks, embeddings)
        vector_store.save_local(str(faiss_path))

        # 记录已索引文件
        meta = {}
        for f in KNOWLEDGE_DIR.rglob("*"):
            if f.is_file():
                meta[str(f.relative_to(KNOWLEDGE_DIR))] = str(f.stat().st_mtime)
        _save_indexed_files(meta)

    vector_retriever = vector_store.as_retriever(search_kwargs={"k": 3})

    # BM25 需要文档，重新加载
    loader = DirectoryLoader(
        str(KNOWLEDGE_DIR), glob="**/*.*",
        loader_cls=TextLoader, loader_kwargs={"encoding": "utf-8"}, silent_errors=True,
    )
    docs = loader.load()
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = splitter.split_documents(docs)

    bm25_retriever = BM25Retriever.from_documents(chunks)
    bm25_retriever.k = 3

    _retriever = EnsembleRetriever(
        retrievers=[bm25_retriever, vector_retriever],
        weights=[0.4, 0.6],
    )
    return _retriever


@tool
def search_knowledge_base(query: str) -> str:
    """在知识库中搜索相关信息。支持 PDF/MD/TXT 文档的混合检索。"""
    global _retriever
    if _retriever is None:
        _retriever = _build_index()
    if _retriever is None:
        return "知识库为空或尚未索引。请在 knowledge/ 目录下添加文档后调用 reindex。"

    try:
        docs = _retriever.invoke(query)
        if not docs:
            return "未找到相关内容。"
        results = []
        for i, doc in enumerate(docs, 1):
            source = doc.metadata.get("source", "unknown")
            results.append(f"[{i}] {source}\n{doc.page_content}")
        return "\n\n---\n\n".join(results)
    except Exception as e:
        return f"ERROR: 检索失败 - {e}"
