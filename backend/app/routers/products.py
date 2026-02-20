from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models import Product
from app.schemas import ProductResponse

router = APIRouter(prefix="/api/products", tags=["products"])


@router.get("", response_model=list[ProductResponse])
async def list_products(
    category_id: int | None = Query(None),
    db: AsyncSession = Depends(get_db),
):
    q = select(Product).options(selectinload(Product.category)).order_by(Product.id)
    if category_id is not None:
        q = q.where(Product.category_id == category_id)
    result = await db.execute(q)
    products = result.scalars().all()
    return [
        ProductResponse(
            id=p.id,
            name=p.name,
            image_url=p.image_url,
            price=p.price,
            category_id=p.category_id,
            max_quantity=p.max_quantity,
            category_name=p.category.name if p.category else None,
        )
        for p in products
    ]
