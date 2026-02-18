from passlib.context import CryptContext
from datetime import datetime, timedelta, timezone
from jose import JWTError, jwt
from typing import Optional

pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")

# Настройки для JWT
SECRET_KEY = "your-secret-key-here"  # ← Замени на реальный секретный ключ!
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

def hash_password(pas: str) -> str:
    return pwd_context.hash(pas)

def verify_password(pwd: str, hash_pwd: str) -> bool:
    return pwd_context.verify(pwd, hash_pwd)

def create_access_token(data: dict, expires_delta: Optional[int] = 15) -> str:
    """
    Создаёт JWT-токен для аутентификации.
    
    Параметры:
        data: dict - Данные для включения в токен (например, {"sub": "username"})
        expires_delta: Optional[timedelta] - Время жизни токена
    
    Возвращает:
        Строку с токеном
    """
    to_encode = data.copy()    
    expire = datetime.now(timezone.utc) + timedelta(minutes=expires_delta)    
    to_encode.update({"exp": expire})
    
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(token: str) -> Optional[str]:
    """
    Проверяет валидность токена и извлекает имя пользователя.
    
    Параметры:
        token: str - JWT-токен
    
    Возвращает:
        Имя пользователя (строка) или None если токен невалиден
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        return username
    except JWTError:
        return None