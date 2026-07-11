from data.database import engine, Base

async def create_db_tables():
    # ESLATMA: Agar ma'lumotlar bazasini Alembic migratsiyalari orqali boshqarayotgan bo'lsangiz,
    # quyidagi line-ni o'chirib qo'yishingiz yoki ishlatmasligingiz tavsiya etiladi.
    # Bu funksiya tezkor local testlar uchun jadval yaratib berishga mo'ljallangan.
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
