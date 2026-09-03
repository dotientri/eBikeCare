from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.orm import sessionmaker
from typing import AsyncGenerator # ◄ 1. Import thêm cái này

DATABASE_URL = "postgresql+asyncpg://admin:Tri0285%40@localhost:5432/ev_maintenance_db"
engine = create_async_engine(DATABASE_URL, echo=True)

# ◄ 2. Sửa từ AsyncSession thành AsyncGenerator[AsyncSession, None]
async def get_session() -> AsyncGenerator[AsyncSession, None]: 
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with async_session() as session:
        yield session # ◄ Vì có chữ yield nên hàm này bắt buộc phải là AsyncGenerator
