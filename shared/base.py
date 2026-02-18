from sqlalchemy import Boolean, Integer, DateTime, String, select
from sqlalchemy.orm import DeclarativeBase, mapped_column, Mapped, declared_attr
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession

class Base(DeclarativeBase):
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    
    # ✅ ПРАВИЛЬНО: created_at НЕ обновляется
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.now(timezone.utc)
    )
    
    # ✅ ПРАВИЛЬНО: updated_at обновляется при изменении
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.now(timezone.utc),
        onupdate=datetime.now(timezone.utc)
    )
    
    @declared_attr
    def __tablename__(cls) -> str:
        return f"{cls.__name__.lower()}s"  # Product → products
    
    def __str__(self):
        return f"{self.__class__.__name__} №{self.id}"  # ✅ Исправлено!
    
    def __repr__(self):
        return f"<{self.__class__.__name__}(id={self.id})>"
    
    # ✅ Простые методы БЕЗ автоматического коммита
    @classmethod
    async def create(cls, session: AsyncSession, **kwargs):
        obj = cls(**kwargs)
        session.add(obj)
        await session.commit()
        await session.refresh(obj) # Обновляем объект
        return obj
    
    @classmethod
    async def get(cls, session: AsyncSession, id: int):
        return await session.get(cls, id)
    
    @classmethod
    async def get_all(cls, session: AsyncSession):
        stmt = select(cls)
        res = await session.execute(stmt)
        return res.scalars().all()
    
    @classmethod
    async def update(cls, session: AsyncSession, id: int, **kwargs):
        obj = await session.get(cls, id)
        if not obj:
            return None
        for key, value in kwargs.items():
            if hasattr(obj, key):
                setattr(obj, key, value)
        await session.commit()
        await session.refresh(obj)
        return obj
    
    @classmethod
    async def delete(cls, session: AsyncSession, id: int) -> bool:
        obj = await session.get(cls, id)
        if not obj:
            return False
        await session.delete(obj)
        await session.commit()
        return True
    