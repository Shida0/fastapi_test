from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional

class OrderBase(BaseModel):
    user_id: int  # было customer_id

class OrderCreate(OrderBase):
    product_ids: List[int]

class OrderUpdate(BaseModel):
    user_id: Optional[int] = None

class OrderResponse(OrderBase):
    id: int
    created_at: datetime
    updated_at: datetime
    # Опционально: список товаров в заказе (упрощённо, только id)
    product_ids: List[int] = []

    class Config:
        from_attributes = True