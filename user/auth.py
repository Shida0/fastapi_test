from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from shared import get_session  # зависимость для получения сессии БД
from .user import User
from .user_schema import UserResponse
from .auth_schema import RegisterRequest, LoginRequest, TokenResponse
from .auth_utils import hash_password, verify_password, create_access_token, verify_token

router = APIRouter(prefix="/auth", tags=["Authentication"])
security = HTTPBearer()  # для извлечения токена из заголовка Authorization


# ---------- Зависимость: получить текущего пользователя по токену ----------
async def get_current_user(
    cred: HTTPAuthorizationCredentials = Depends(security),
    session: AsyncSession = Depends(get_session)
) -> User:
    """
    Проверяет токен, извлекает имя пользователя, загружает пользователя из БД.
    Если что-то не так — выбрасывает HTTP 401.
    """
    token = cred.credentials
    username = verify_token(token)  # функция из auth_utils, возвращает имя или None
    if not username:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = await User.get_by_username(session, username)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


# ---------- Регистрация ----------
@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(
    request: RegisterRequest,
    session: AsyncSession = Depends(get_session)
):
    """
    1. Проверяет, не занято ли имя.
    2. Хеширует пароль.
    3. Создаёт пользователя.
    4. Возвращает JWT токен.
    """
    # Проверяем, существует ли пользователь с таким именем
    existing_user = await User.get_by_username(session, request.name)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username already taken"
        )

    # Хешируем пароль
    hashed_password = hash_password(request.password)

    # Создаём пользователя через базовый метод create (из Base)
    new_user = await User.create(
        session,
        name=request.name,
        is_seller=request.is_seller,
        password=hashed_password
    )

    # Генерируем JWT
    access_token = create_access_token(data={"sub": new_user.name})
    return TokenResponse(access_token=access_token)


# ---------- Вход (логин) ----------
@router.post("/login", response_model=TokenResponse)
async def login(
    request: LoginRequest,
    session: AsyncSession = Depends(get_session)
):
    """
    1. Ищет пользователя по имени.
    2. Проверяет пароль.
    3. Возвращает JWT.
    """
    print("login called")  # временно
    user = await User.get_by_username(session, request.name)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )

    if not verify_password(request.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )

    access_token = create_access_token(data={"sub": user.name})
    return TokenResponse(access_token=access_token)


# ---------- Информация о текущем пользователе (защищённый эндпоинт) ----------
@router.get("/me", response_model=UserResponse)
async def read_current_user(
    current_user: User = Depends(get_current_user)
):
    """
    Возвращает данные авторизованного пользователя.
    Требуется заголовок Authorization: Bearer <token>
    """
    return current_user.to_pydantic()