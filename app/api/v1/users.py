from fastapi import APIRouter

from app.api.deps import CurrentUser
from app.schemas.user import UserResponse

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/me")
async def read_current_user(current_user: CurrentUser) -> UserResponse:
    return current_user