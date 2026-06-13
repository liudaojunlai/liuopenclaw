import tiktoken

_encoding = tiktoken.get_encoding("cl100k_base")


def count_tokens(text: str) -> int:
    return len(_encoding.encode(text))


def truncate_to_budget(text: str, max_tokens: int) -> str:
    tokens = _encoding.encode(text)
    if len(tokens) <= max_tokens:
        return text
    truncated = _encoding.decode(tokens[:max_tokens])
    return truncated + f"\n...[truncated, full content: {len(tokens)} tokens]"
