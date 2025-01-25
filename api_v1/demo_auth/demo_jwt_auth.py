from fastapi import APIRouter, Depends
from fastapi.security import HTTPBearer
from pydantic import BaseModel

from users.schemas import UserSchema
from api_v1.demo_auth.helpers import create_access_token, create_refresh_token, ACCESS_TOKEN_TYPE, REFRESH_TOKEN_TYPE
from api_v1.demo_auth.validation import (
    get_jwt_token_payload,
    UserGetterFromToken,
    validate_auth_user,
)


class TokenInfo(BaseModel):
    access_token: str
    refresh_token: str | None = None
    token_type: str = "Bearer"


http_bearer = HTTPBearer(auto_error=False)


router = APIRouter(prefix="/jwt", tags=["JWT"], dependencies=[Depends(http_bearer)])


@router.post("/login/", response_model=TokenInfo)
def auth_user_issue_jwt(user: UserSchema = Depends(validate_auth_user)) -> TokenInfo:
    access_token = create_access_token(user)
    refresh_token = create_refresh_token(user)

    return TokenInfo(access_token=access_token, refresh_token=refresh_token)


@router.get("/users/me/")
def auth_user_check_self_info(
    payload: dict = Depends(get_jwt_token_payload),
    user: UserSchema = Depends(UserGetterFromToken(ACCESS_TOKEN_TYPE)),
):
    iat = payload.get("iat")
    return {
        "username": user.username,
        "email": user.email,
        "logged_in_at": iat,
    }


@router.post("/refresh/", response_model=TokenInfo, response_model_exclude_none=True)
def auth_refresh_jwt(user: UserSchema = Depends(UserGetterFromToken(REFRESH_TOKEN_TYPE))):
    access_token: str = create_access_token(user)
    return TokenInfo(access_token=access_token)
