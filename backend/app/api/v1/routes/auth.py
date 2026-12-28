from fastapi import APIRouter, HTTPException, Request, status

from app.api.deps import CurrentUserDependency, SessionDependency
from app.core.rate_limit import SlidingWindowRateLimiter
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
login_rate_limiter = SlidingWindowRateLimiter(max_attempts=10, window_seconds=300)
register_rate_limiter = SlidingWindowRateLimiter(
    max_attempts=30, window_seconds=600
)


def client_host(request: Request) -> str:
    return request.client.host if request.client else "unknown"


@auth_router.post(
    "/register", response_model=UserRead, status_code=status.HTTP_201_CREATED
)
async def register_user(
    payload: UserRegisterRequest,
    session: SessionDependency,
    request: Request,
) -> UserRead:
    if not register_rate_limiter.allow(client_host(request)):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many registration attempts. Please try again later.",
        )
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
    payload: UserLoginRequest,
    session: SessionDependency,
    request: Request,
) -> AccessTokenResponse:
    rate_limit_key = f"{client_host(request)}:{payload.email.lower()}"
    if not login_rate_limiter.allow(rate_limit_key):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many login attempts. Please try again later.",
        )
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
