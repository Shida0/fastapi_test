from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from shared import get_session
from user.auth import get_current_user
from user.user import User
from .order import Order
from .order_schema import OrderCreate, OrderResponse

router = APIRouter(prefix="/orders", tags=["orders"])


@router.post("/add", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
async def add_order(
    request: OrderCreate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
) -> OrderResponse:
    """Создаёт новый заказ для текущего пользователя."""
    if not request.product_ids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Product list cannot be empty"
        )

    try:
        new_order = await Order.create_order(session, current_user, request.product_ids)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    return new_order.to_pydantic()


@router.get("/all", response_model=List[OrderResponse])
async def get_my_orders(
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
) -> List[OrderResponse]:
    """Возвращает все заказы текущего пользователя."""
    orders = await Order.get_all(session, current_user.id)
    return [order.to_pydantic() for order in orders]


@router.delete("/delete/{order_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_order(
    order_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
) -> None:
    """Удаляет заказ по ID (только свой)."""
    order = await Order.get(session, order_id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )

    if order.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this order"
        )

    await Order.delete(session, order_id)