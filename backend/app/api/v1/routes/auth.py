from fastapi import APIRouter, HTTPException, status

from app.api.deps import CurrentUserDependency, SessionDependency
from app.schemas.auth import (
    AccessTokenResponse,
    UserLoginRequest,
    UserRead,
    UserRegisterRequest,
)
from app.services.auth_service import (
    AuthService,
    EmailAlreadyRegisteredError,
    InvalidCredentialsError,
)

auth_router = APIRouter(prefix="/auth", tags=["auth"])


@auth_router.post(
    "/register", response_model=UserRead, status_code=status.HTTP_201_CREATED
)
async def register_user(
    payload: UserRegisterRequest, session: SessionDependency
) -> UserRead:
    try:
        user = await AuthService(session).register_user(payload)
    except EmailAlreadyRegisteredError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email is already registered",
        ) from None
    return UserRead.model_validate(user)


@auth_router.post("/login", response_model=AccessTokenResponse)
async def login_user(
    payload: UserLoginRequest, session: SessionDependency
) -> AccessTokenResponse:
    try:
        user = await AuthService(session).authenticate_user(payload)
    except InvalidCredentialsError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        ) from None
    return AuthService(session).issue_access_token(user)


@auth_router.get("/me", response_model=UserRead)
async def read_current_user(current_user: CurrentUserDependency) -> UserRead:
    return UserRead.model_validate(current_user)
