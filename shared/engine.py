import os
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

# Определяем абсолютный путь к папке проекта (на два уровня выше от engine.py, если нужно)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # корень проекта
DB_PATH = os.path.join(BASE_DIR, "shop.db")

engine = create_async_engine(
    url=f"sqlite+aiosqlite:///{DB_PATH}",
    echo=True,
    future=True,
)

maker = async_sessionmaker(
    engine,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False
)

async def get_session():
    async with maker() as session:
        yield session
        
print(DB_PATH)