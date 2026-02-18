from sqlalchemy import Column, Integer, String, ForeignKey, Table, select
from sqlalchemy.orm import relationship, mapped_column, Mapped 
from sqlalchemy.ext.asyncio import AsyncSession

from .product_schema import ProductResponse
from shared import Base

order_product_association = Table(
    "order_product",
    Base.metadata,
    Column("order_id", ForeignKey("orders.id", ondelete="CASCADE"), primary_key=True),
    Column("product_id", ForeignKey("products.id", ondelete="CASCADE"), primary_key=True),
)

class Product(Base):
    name: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    description: Mapped[str] = mapped_column(String, nullable=False)
    price: Mapped[int] = mapped_column(Integer, nullable=False)
    
    seller_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"))
    seller: Mapped["User"] = relationship(back_populates="products") # type: ignore
    
    orders: Mapped[list["Order"]] = relationship(secondary=order_product_association, back_populates="products", lazy="selectin") # type: ignore
    
    def to_pydantic(self) -> ProductResponse:
        return ProductResponse(
            id=self.id,
            name=self.name,
            description=self.description,
            price=self.price,
            seller_id=self.seller_id,
            created_at=self.created_at,
            updated_at=self.updated_at
        )
        
    @classmethod
    async def get_by_name(cls, session: AsyncSession, name: str):
        stmt = select(cls).where(cls.name == name)
        result = await session.execute(stmt)
        return result.scalar_one_or_none()
    
    @classmethod
    async def search_product(
        cls,
        title: str,  # параметр запроса, например /catalog/search?title=iphone
        session: AsyncSession
    ):
        stmt = select(Product).where(Product.name.ilike(f"%{title}%"))
        result = await session.execute(stmt)
        products = result.scalars().all()
        print(products)
        return products