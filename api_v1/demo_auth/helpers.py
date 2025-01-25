from datetime import timedelta

from users.schemas import UserSchema
from auth import utils as auth_utils
from config import settings

TOKEN_TYPE_FIELD = "type"
ACCESS_TOKEN_TYPE = "access"
REFRESH_TOKEN_TYPE = "refresh"


def create_jwt(
    token_data: dict,
    token_type: str,
    expire_minutes: int = settings.auth_jwt.access_token_expire_minutes,
    expire_timedelta: timedelta | None = None,
) -> str:
    jwt_payload = {TOKEN_TYPE_FIELD: token_type}
    jwt_payload.update(token_data)
    return auth_utils.encode_jwt(
        payload=jwt_payload,
        expire_timedelta=expire_timedelta,
        expire_minutes=expire_minutes,
    )


def create_access_token(user: UserSchema) -> str:
    jwt_payload = {
        "sub": user.username,
        "username": user.username,
        "email": user.email,
    }
    return create_jwt(
        token_data=jwt_payload,
        token_type=ACCESS_TOKEN_TYPE,
    )


def create_refresh_token(user: UserSchema) -> str:
    jwt_payload = {"sub": user.username}
    return create_jwt(
        token_data=jwt_payload,
        token_type=REFRESH_TOKEN_TYPE,
        expire_timedelta=timedelta(days=settings.auth_jwt.refresh_token_expire_days),
    )
