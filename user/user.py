from sqlalchemy import Boolean, String, select
from sqlalchemy.orm import relationship, mapped_column, Mapped
from sqlalchemy.ext.asyncio import AsyncSession

from shared import Base
from .user_schema import UserCreate, UserResponse

class User(Base):
    name: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    is_seller: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    password: Mapped[str] = mapped_column(String, nullable=False)
    
    products: Mapped[list["Product"]] = relationship(back_populates="seller", cascade="all, delete-orphan", lazy="selectin" ) # pyright: ignore
    orders: Mapped[list["Order"]] = relationship(back_populates="user", cascade="all, delete-orphan", lazy="selectin" ) # pyright: ignore
    
    
    def to_pydantic(self) -> UserResponse:
        return UserResponse(
            id=self.id,
            name=self.name,
            is_seller=self.is_seller,
            created_at=self.created_at,
            updated_at=self.updated_at
        )
    
    @classmethod
    async def get_by_username(cls, session: AsyncSession, username: str):
        """Возвращает пользователя по имени или None, если не найден."""
        stmt = select(cls).where(cls.name == username)
        result = await session.execute(stmt)
        return result.scalar_one_or_none()