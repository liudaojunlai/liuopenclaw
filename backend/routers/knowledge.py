from pathlib import Path

from fastapi import APIRouter, Depends

from auth import verify_token
from config import BASE_DIR
from tools.search_knowledge import _build_index, KNOWLEDGE_DIR, STORAGE_DIR

router = APIRouter()


@router.post("/api/knowledge/reindex")
async def reindex(_=Depends(verify_token)):
    import tools.search_knowledge as sk
    sk._retriever = None
    result = _build_index()
    if result is None:
        return {"success": False, "message": "No documents found in knowledge/"}
    return {"success": True, "message": "Reindex complete"}


@router.get("/api/knowledge/status")
async def status(_=Depends(verify_token)):
    indexed_files = 0
    if KNOWLEDGE_DIR.exists():
        indexed_files = sum(1 for _ in KNOWLEDGE_DIR.rglob("*") if _.is_file())
    index_exists = (STORAGE_DIR / "faiss_index" / "index.faiss").exists()
    return {
        "indexed_files": indexed_files,
        "index_exists": index_exists,
        "knowledge_dir": str(KNOWLEDGE_DIR),
    }
