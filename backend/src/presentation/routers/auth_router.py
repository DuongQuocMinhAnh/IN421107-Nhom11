"""FastAPI authentication router: register, login, refresh, logout, and me."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from src.application.dtos.auth_dto import (
    LoginRequest,
    LogoutRequest,
    RefreshTokenRequest,
    RegisterRequest,
    TokenResponse,
    UserInfoResponse,
)
from src.application.interfaces.security import (
    AuthenticationError,
    IPasswordHasher,
)
from src.infrastructure.security.jwt_provider import JwtTokenProvider
from src.presentation.auth_dependencies import (
    AuthUser,
    InMemoryAuthStore,
    get_auth_store,
    get_current_user,
    get_password_hasher,
    get_token_provider,
)

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


def _build_token_response(
    user: AuthUser,
    access_token: str,
    refresh_token: str,
    token_provider: JwtTokenProvider,
) -> TokenResponse:
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=token_provider.access_token_expire_minutes * 60,
        user=UserInfoResponse(
            id=user.id,
            full_name=user.full_name,
            email=user.email,
            role=user.role,
        ),
    )


@router.post(
    "/register",
    response_model=UserInfoResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Đăng ký tài khoản mới (mật khẩu băm bằng Argon2id)",
)
async def register(
    request: RegisterRequest,
    hasher: IPasswordHasher = Depends(get_password_hasher),
    auth_store: InMemoryAuthStore = Depends(get_auth_store),
) -> UserInfoResponse:
    if auth_store.get_by_email(request.email) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email đã được đăng ký.",
        )

    user = auth_store.create_user(
        full_name=request.full_name,
        email=request.email,
        password_hash=hasher.hash_password(request.password),
        role=request.role,
    )
    return UserInfoResponse(
        id=user.id,
        full_name=user.full_name,
        email=user.email,
        role=user.role,
    )


@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Đăng nhập và cấp cặp JWT Access + Refresh Token",
)
async def login(
    request: LoginRequest,
    hasher: IPasswordHasher = Depends(get_password_hasher),
    token_provider: JwtTokenProvider = Depends(get_token_provider),
    auth_store: InMemoryAuthStore = Depends(get_auth_store),
) -> TokenResponse:
    user = auth_store.get_by_email(request.email)
    if user is None or not hasher.verify_password(request.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email hoặc mật khẩu không chính xác.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = token_provider.create_access_token(
        user_id=user.id, email=user.email, role=user.role
    )
    refresh_token = token_provider.create_refresh_token(
        user_id=user.id, email=user.email, role=user.role
    )
    return _build_token_response(user, access_token, refresh_token, token_provider)


@router.post(
    "/refresh",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Xoay vòng (rotation) cặp JWT Access + Refresh Token",
)
async def refresh(
    request: RefreshTokenRequest,
    token_provider: JwtTokenProvider = Depends(get_token_provider),
    auth_store: InMemoryAuthStore = Depends(get_auth_store),
) -> TokenResponse:
    try:
        new_access, new_refresh, claims = token_provider.rotate_refresh_token(
            request.refresh_token
        )
    except AuthenticationError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=exc.message,
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    user = auth_store.get_by_id(UUID(str(claims["sub"])))
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Người dùng không còn tồn tại.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return _build_token_response(user, new_access, new_refresh, token_provider)


@router.post(
    "/logout",
    status_code=status.HTTP_200_OK,
    summary="Đăng xuất và thu hồi Refresh Token",
)
async def logout(
    request: LogoutRequest,
    token_provider: JwtTokenProvider = Depends(get_token_provider),
) -> dict[str, str]:
    try:
        token_provider.revoke_refresh_token(request.refresh_token)
    except AuthenticationError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=exc.message,
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc
    return {"message": "Đăng xuất thành công."}


@router.get(
    "/me",
    response_model=UserInfoResponse,
    status_code=status.HTTP_200_OK,
    summary="Xem thông tin tài khoản hiện tại",
)
async def get_me(
    current_user: AuthUser = Depends(get_current_user),
) -> UserInfoResponse:
    return UserInfoResponse(
        id=current_user.id,
        full_name=current_user.full_name,
        email=current_user.email,
        role=current_user.role,
    )
