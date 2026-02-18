from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class ProductBase(BaseModel):
    name: str
    description: str
    price: int

class ProductCreate(ProductBase):
    """При создании товара seller_id не передаётся — берётся из токена."""
    pass

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[int] = None
    # seller_id изменять нельзя — только через создание

class ProductResponse(ProductBase):
    id: int
    seller_id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True