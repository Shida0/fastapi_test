from sqlalchemy import ForeignKey
from sqlalchemy.orm import relationship, mapped_column, Mapped 
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .order_schema import OrderResponse
from shared import Base
from user.user import User
from product import Product, order_product_association   # для проверки товаров

class Order(Base):
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    user: Mapped["User"] = relationship(back_populates="orders", lazy="joined") # type: ignore

    products: Mapped[list["Product"]] = relationship( # type: ignore
        secondary=order_product_association, back_populates="orders", lazy="selectin"
    )
    
    def to_pydantic(self) -> OrderResponse:
        return OrderResponse(
            id=self.id,
            user_id=self.user_id,
            created_at=self.created_at,
            updated_at=self.updated_at,
            product_ids=[p.id for p in self.products]  # добавим список id товаров
        )
        
    @classmethod
    async def create_order(cls, session: AsyncSession, current_user: User, product_ids: int):
        # Загружаем все товары одним запросом
        stmt = select(Product).where(Product.id.in_(product_ids))
        result = await session.execute(stmt)
        products = result.scalars().all()
        
        if len(products) != len(product_ids):
            found_ids = {p.id for p in products}
            missing_ids = set(product_ids) - found_ids
            missing = [Product.get(session, p_id).name for p_id in missing_ids]
            raise ValueError(f"These products aren't exist: {missing}")
        
        new_order = await cls.create(session, user_id=current_user.id)
        
        new_order.products = products
        await session.commit()           # фиксируем связи в таблице order_product
        await session.refresh(new_order) # обновляем объект (загружаем товары)
        return new_order
    
    @classmethod
    async def get_all(cls, session: AsyncSession, user_id: int) -> list["Order"]:
        """Возвращает все заказы указанного пользователя."""
        stmt = select(cls).where(cls.user_id == user_id)
        result = await session.execute(stmt)
        return result.scalars().all()