import uuid
from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import oauth2_scheme, decode_token
from app.models.user import User
from app.services.auth_service import get_user_by_id


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    payload = decode_token(token)
    user_id_str: str | None = payload.get("sub")
    if not user_id_str:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    user = await get_user_by_id(db, uuid.UUID(user_id_str))
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User inactive or not found")
    return user


async def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """Require user to have the 'admin' role or can_manage_roles permission."""
    role = current_user.role
    if not role:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No role assigned")
    if role.name != "admin" and not role.permissions.get("can_manage_roles", False):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")
    return current_user


async def require_deploy_permission(current_user: User = Depends(get_current_user)) -> User:
    role = current_user.role
    if not role:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No role assigned")
    if role.name != "admin" and not role.permissions.get("can_deploy", False):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Deploy permission required")
    return current_user
