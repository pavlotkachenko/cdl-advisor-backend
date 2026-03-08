"""Authentication routes."""
from fastapi import APIRouter, HTTPException, Depends, status

from app.database import get_db
from app.auth import verify_password, create_access_token, require_auth
from app.schemas import LoginRequest, TokenResponse, UserResponse

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
async def login(data: LoginRequest):
    with get_db() as conn:
        row = conn.execute("SELECT id, email, password_hash, first_name, last_name, role FROM users WHERE email = ?",
                           (data.email,)).fetchone()
    if row is None or not verify_password(data.password, row["password_hash"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")

    token = create_access_token({"sub": str(row["id"])})
    return TokenResponse(access_token=token)


@router.get("/me", response_model=UserResponse)
async def me(user: dict = Depends(require_auth)):
    return UserResponse(**user)
