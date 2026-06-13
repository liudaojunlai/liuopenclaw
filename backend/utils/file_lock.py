import asyncio
from contextlib import asynccontextmanager


class FileLock:
    def __init__(self):
        self._locks: dict[str, asyncio.Lock] = {}

    @asynccontextmanager
    async def acquire(self, path: str):
        if path not in self._locks:
            self._locks[path] = asyncio.Lock()
        async with self._locks[path]:
            yield


file_lock = FileLock()
