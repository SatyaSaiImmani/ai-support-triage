from fastapi import FastAPI, Depends
import redis.asyncio as redis
from contextlib import asynccontextmanager
from dotenv import load_dotenv
import os

load_dotenv()

async def lifespan(app: FastAPI):
    app.state.redis = redis.from_url(f"redis://{os.environ.get('MACHINE_HOST')}:{os.environ.get('REDIS_PORT')}",
                                     decode_responses=True)
    yield
    
    await app.state.redis.close()


app = FastAPI(lifespan=lifespan)


@app.get("/health")
def health():
    return {"status":"ok"}

async def get_redis():
    return app.state.redis

@app.get("/cache/{key}")
async def get_value(key: str, r: redis.Redis = Depends(get_redis)):
    # Basic get/set operations
    val = await r.get(key)
    if not val:
        await r.set(key, "cached_value", ex=60)  # Expires in 60 seconds
        return {"status": "miss", "value": "cached_value"}
    return {"status": "hit", "value": val}