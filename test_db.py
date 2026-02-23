import asyncio
import asyncpg

async def test():
    try:
        conn = await asyncpg.connect("postgresql://postgres:123456@localhost:5432/online_market")
        version = await conn.fetchval("SELECT version()")
        print("Connected:", version[:60])
        await conn.close()
        return True
    except Exception as e:
        print("Error:", e)
        return False

if __name__ == "__main__":
    asyncio.run(test())
