import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models import Product, SiteSetting, Category
from app.schemas import ProductCreate, ProductResponse, LandingSettingsUpdate

router = APIRouter(prefix="/api/admin", tags=["admin"])

UPLOAD_DIR = Path(__file__).resolve().parent.parent.parent / "uploads"
LANDING_DESKTOP = "landing_desktop_image"
LANDING_MOBILE = "landing_mobile_image"


def _ensure_upload_dir():
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/products", response_model=ProductResponse)
async def add_product(data: ProductCreate, db: AsyncSession = Depends(get_db)):
    product = Product(
        name=data.name,
        image_url=data.image_url,
        price=data.price,
        category_id=data.category_id,
        max_quantity=data.max_quantity,
    )
    db.add(product)
    await db.flush()
    await db.refresh(product)
    if product.category_id:
        await db.refresh(product, ["category"])
    return ProductResponse(
        id=product.id,
        name=product.name,
        image_url=product.image_url,
        price=product.price,
        category_id=product.category_id,
        max_quantity=product.max_quantity,
        category_name=product.category.name if product.category else None,
    )


@router.post("/upload")
async def upload_file(file: UploadFile):
    _ensure_upload_dir()
    ext = Path(file.filename or "").suffix or ".jpg"
    if ext.lower() not in (".jpg", ".jpeg", ".png", ".webp", ".gif"):
        ext = ".jpg"
    name = f"{uuid.uuid4().hex}{ext}"
    path = UPLOAD_DIR / name
    content = await file.read()
    path.write_bytes(content)
    return {"url": f"/uploads/{name}"}


@router.get("/settings/landing")
async def get_landing_settings(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(SiteSetting).where(
            SiteSetting.key.in_([LANDING_DESKTOP, LANDING_MOBILE])
        )
    )
    rows = {r.key: r.value for r in result.scalars().all()}
    return {
        "desktopImage": rows.get(LANDING_DESKTOP),
        "mobileImage": rows.get(LANDING_MOBILE),
    }


@router.put("/settings/landing")
async def update_landing_settings(
    data: LandingSettingsUpdate,
    db: AsyncSession = Depends(get_db),
):
    for key, value in [
        (LANDING_DESKTOP, data.desktop_image),
        (LANDING_MOBILE, data.mobile_image),
    ]:
        if value is None:
            continue
        result = await db.execute(select(SiteSetting).where(SiteSetting.key == key))
        row = result.scalar_one_or_none()
        if row:
            row.value = value
        else:
            db.add(SiteSetting(key=key, value=value))
    await db.flush()
    return {"ok": True}
