from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query  # <-- импортируем Query
from sqlalchemy.ext.asyncio import AsyncSession

from shared import get_session
from user.auth import get_current_user
from user.user import User
from .product import Product
from .product_schema import ProductCreate, ProductResponse, ProductUpdate

router = APIRouter(prefix="/catalog", tags=["catalog"])


@router.get("/all", response_model=list[ProductResponse])
async def get_all_products(
    session: AsyncSession = Depends(get_session)
) -> list[ProductResponse]:
    products = await Product.get_all(session)
    return [p.to_pydantic() for p in products]

@router.get("/search", response_model=list[ProductResponse])
async def search_product(
    title: Optional[str] = Query(None, description="Поисковый запрос"),  # <-- явно Query(None)
    session: AsyncSession = Depends(get_session)
) -> list[ProductResponse]:
    """
    Поиск товаров по названию.
    Если параметр не указан или пуст, возвращает все товары.
    """
    if not title:
        products = await Product.get_all(session)
    else:
        products = await Product.search_product(title, session)
    return [p.to_pydantic() for p in products]

@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: int,
    session: AsyncSession = Depends(get_session)
) -> ProductResponse:
    product = await Product.get(session, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product.to_pydantic()

# ----- Защищённые эндпоинты (требуется авторизация) -----
@router.post("/add", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
async def add_product(
    request: ProductCreate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)  # любой аутентифицированный пользователь
) -> ProductResponse:
    """
    Добавляет новый товар.
    Если пользователь ещё не продавец — он автоматически становится продавцом.
    """
    # Проверяем уникальность имени
    existing = await Product.get_by_name(session, request.name)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Product with this name already exists"
        )

    # Если пользователь не продавец — обновляем его статус
    if not current_user.is_seller:
        await User.update(session, current_user.id, is_seller=True)
        # Обновляем объект current_user (опционально, можно перезапросить)
        current_user.is_seller = True

    # Создаём товар
    new_product = await Product.create(
        session,
        name=request.name,
        description=request.description,
        price=request.price,
        seller_id=current_user.id
    )
    return new_product.to_pydantic()


@router.put("/update/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: int,
    request: ProductUpdate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
) -> ProductResponse:
    """
    Обновляет данные товара.
    Только владелец (продавец, создавший товар) может его обновить.
    """
    product = await Product.get(session, product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    # Проверяем, что текущий пользователь — владелец
    if product.seller_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this product"
        )

    update_data = request.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No data to update"
        )

    updated_product = await Product.update(session, product_id, **update_data)
    return updated_product.to_pydantic()


@router.delete("/delete/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(
    product_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
) -> None:
    """
    Удаляет товар.
    Только владелец может удалить свой товар.
    """
    product = await Product.get(session, product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    if product.seller_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this product"
        )

    await Product.delete(session, product_id)
    # Возвращаем 204 No Content