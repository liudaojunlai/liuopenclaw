from typing import Optional

from fastapi import Header, HTTPException

from config import settings


async def verify_token(authorization: Optional[str] = Header(None)):
    if not settings.enable_auth:
        return
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid authorization header")
    token = authorization.split(" ", 1)[1]
    if token != settings.api_secret_key:
        raise HTTPException(status_code=403, detail="Invalid token")
