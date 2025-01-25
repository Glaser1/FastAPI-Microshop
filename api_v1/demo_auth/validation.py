from fastapi import Depends, HTTPException, status, Form
from fastapi.security import OAuth2PasswordBearer
from jwt.exceptions import InvalidTokenError

from api_v1.demo_auth.helpers import TOKEN_TYPE_FIELD
from api_v1.demo_auth.crud import users_db
from users.schemas import UserSchema
from auth import utils as auth_utils

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/demo_auth/jwt/login/")


def validate_auth_user(username: str = Form(), password: str = Form()) -> UserSchema:
    unauth_exc = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="invalid username or password",
    )

    if not (user := users_db.get(username)):
        raise unauth_exc

    if not user.active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="inactive user",
        )

    if auth_utils.validate_password(
        password=password,
        hashed_password=user.password,
    ):
        return user

    raise unauth_exc


def get_jwt_token_payload(token: str = Depends(oauth2_scheme)) -> dict:
    try:
        payload = auth_utils.decode_jwt(token=token)
    except InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="invalid token error",
        )
    return payload


def validate_token_type(payload: dict, token_type: str) -> bool:
    current_token_type: str = payload.get(TOKEN_TYPE_FIELD)
    if current_token_type == token_type:
        return True
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=f"invalid token type {current_token_type!r} expected {token_type!r}",
    )


def get_user_by_token_sub(payload: dict) -> UserSchema:
    username: str | None = payload.get("sub")
    if user := users_db.get(username):
        return user
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="token invalid (user not found)",
    )


class UserGetterFromToken:
    def __init__(self, token_type: str):
        self.token_type = token_type

    def __call__(self, payload: dict = Depends(get_jwt_token_payload)):
        validate_token_type(payload, self.token_type)
        return get_user_by_token_sub(payload)
