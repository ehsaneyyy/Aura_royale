import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import AccessTokenResponse, UserLoginRequest, UserRegisterRequest


class EmailAlreadyRegisteredError(Exception):
    pass


class InvalidCredentialsError(Exception):
    pass


class AuthService:
    def __init__(self, session: AsyncSession) -> None:
        self.user_repository = UserRepository(session)

    async def register_user(self, registration: UserRegisterRequest) -> User:
        normalized_email = registration.email.lower()
        existing_user = await self.user_repository.get_by_email(normalized_email)
        if existing_user is not None:
            raise EmailAlreadyRegisteredError
        new_user = User(
            email=normalized_email,
            hashed_password=hash_password(registration.password),
            full_name=registration.full_name.strip(),
        )
        return await self.user_repository.create(new_user)

    async def authenticate_user(self, login: UserLoginRequest) -> User:
        user = await self.user_repository.get_by_email(login.email.lower())
        if user is None or not verify_password(login.password, user.hashed_password):
            raise InvalidCredentialsError
        return user

    def issue_access_token(self, user: User) -> AccessTokenResponse:
        return AccessTokenResponse(access_token=create_access_token(str(user.id)))

    async def get_user_by_token_subject(self, subject: str) -> User | None:
        try:
            user_id = uuid.UUID(subject)
        except ValueError:
            return None
        return await self.user_repository.get_by_id(user_id)
