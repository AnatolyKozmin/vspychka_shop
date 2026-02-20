from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

from app.config import settings
from app.models import Base  # noqa: F401 - need to import for Base.metadata


engine = create_async_engine(settings.database_url, echo=False)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


def _add_product_columns_if_missing(conn):
    """Добавить колонки category_id и max_quantity в products, если их ещё нет (SQLite)."""
    if "sqlite" not in str(conn.engine.url):
        return
    cur = conn.execute(text("PRAGMA table_info(products)"))
    cols = [row[1] for row in cur.fetchall()]
    if "category_id" not in cols:
        conn.execute(text("ALTER TABLE products ADD COLUMN category_id INTEGER"))
    if "max_quantity" not in cols:
        conn.execute(text("ALTER TABLE products ADD COLUMN max_quantity INTEGER"))


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        await conn.run_sync(_add_product_columns_if_missing)


async def get_db():
    async with async_session() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
