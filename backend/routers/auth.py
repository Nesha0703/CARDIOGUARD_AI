"""
Authentication API Routes
Simple hospital admin authentication endpoint.
"""

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

router = APIRouter()


class LoginRequest(BaseModel):
    username: str = Field(..., description="Admin username")
    password: str = Field(..., description="Admin password")


@router.post("/login")
async def login(credentials: LoginRequest):
    """Authenticate hospital admin."""
    # Clinical Admin credentials
    if credentials.username == "admin" and credentials.password == "admin@123":
        return {
            "success": True,
            "message": "Authentication successful",
            "user": {
                "username": "admin",
                "role": "System Administrator",
                "name": "Admin"
            },
            "token": "cg-med-session-token-admin-authorized-2026"
        }

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid clinical credentials. Please check your username and password."
    )
