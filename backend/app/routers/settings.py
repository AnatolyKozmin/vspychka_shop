from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models import SiteSetting

router = APIRouter(prefix="/api/settings", tags=["settings"])

LANDING_DESKTOP = "landing_desktop_image"
LANDING_MOBILE = "landing_mobile_image"


@router.get("/landing")
async def get_landing_images(db: AsyncSession = Depends(get_db)):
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
