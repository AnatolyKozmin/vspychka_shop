from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models import Order, OrderItem, Product
from app.schemas import OrderCreate, OrderResponse, OrderItemResponse
from app.telegram_notify import send_order_to_telegram, format_order_message

router = APIRouter(prefix="/api/orders", tags=["orders"])


@router.post("", response_model=OrderResponse)
async def create_order(data: OrderCreate, db: AsyncSession = Depends(get_db)):
    for it in data.items:
        result = await db.execute(select(Product).where(Product.id == it.product_id))
        product = result.scalar_one_or_none()
        if not product:
            raise HTTPException(400, detail=f"Товар с id {it.product_id} не найден")
        if product.max_quantity is not None and it.quantity > product.max_quantity:
            raise HTTPException(
                400,
                detail=f"По товару «{product.name}» максимум {product.max_quantity} шт. на команду",
            )
    order = Order(
        customer_name=data.customer_name,
        team=data.team,
        phone=data.phone,
        comment=data.comment,
    )
    db.add(order)
    await db.flush()

    lines = []
    for it in data.items:
        result = await db.execute(select(Product).where(Product.id == it.product_id))
        product = result.scalar_one_or_none()
        if not product:
            continue
        order_item = OrderItem(order_id=order.id, product_id=product.id, quantity=it.quantity)
        db.add(order_item)
        lines.append(f"  • {product.name} x{it.quantity}")

    await db.flush()
    await db.refresh(order)
    for oi in order.items:
        await db.refresh(oi)
        await db.refresh(oi.product)

    message = format_order_message(
        data.customer_name, data.team, data.phone, lines, data.comment
    )
    await send_order_to_telegram(message)

    items_out = [
        OrderItemResponse(
            product_id=oi.product_id,
            product_name=oi.product.name,
            quantity=oi.quantity,
            price=oi.product.price,
        )
        for oi in order.items
    ]

    return OrderResponse(
        id=order.id,
        customer_name=order.customer_name,
        team=order.team,
        phone=order.phone,
        items=items_out,
        comment=order.comment,
    )
