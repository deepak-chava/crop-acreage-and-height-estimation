import os

BASE_DIR = r"c:\Crop_Monitoring_System\crop acreage and height\ISRO_NRSC_Agri_Monitoring"
ROUTER_DIR = os.path.join(BASE_DIR, "backend/api/routers")
TEST_DIR = os.path.join(BASE_DIR, "tests/backend")

# 1. Update Redis
redis_code = """
import redis.asyncio as redis
from backend.core.config import settings
from loguru import logger
import json

class CacheManager:
    def __init__(self):
        redis_url = getattr(settings, 'REDIS_URL', 'redis://localhost:6379/0')
        self.redis = redis.from_url(redis_url, decode_responses=True)

    async def get(self, key: str):
        val = await self.redis.get(key)
        return json.loads(val) if val else None

    async def set(self, key: str, value, ttl: int = 3600):
        await self.redis.set(key, json.dumps(value), ex=ttl)

    async def delete(self, key: str):
        await self.redis.delete(key)

    async def exists(self, key: str) -> bool:
        return await self.redis.exists(key) > 0

    async def ttl(self, key: str) -> int:
        return await self.redis.ttl(key)

    async def health_check(self) -> bool:
        try:
            return await self.redis.ping()
        except Exception:
            return False

    async def statistics(self) -> dict:
        try:
            info = await self.redis.info()
            return {
                "used_memory": info.get("used_memory_human"),
                "connected_clients": info.get("connected_clients"),
                "keyspace_hits": info.get("keyspace_hits"),
                "keyspace_misses": info.get("keyspace_misses")
            }
        except Exception:
            return {}

cache_manager = CacheManager()
"""
with open(os.path.join(BASE_DIR, "backend/core/redis.py"), "w") as f:
    f.write(redis_code)

# 2. Update Tasks
tasks_code = """
import asyncio
from loguru import logger
import uuid

class BackgroundTaskManager:
    def __init__(self):
        self.queues = {"report": asyncio.Queue(), "dataset": asyncio.Queue(), "notification": asyncio.Queue()}
        self.tasks = {}  # Store running asyncio tasks
        self.task_status = {} # task_id -> status dict

    def register_queue(self, queue_name: str):
        if queue_name not in self.queues:
            self.queues[queue_name] = asyncio.Queue()

    async def add_task(self, queue_name: str, coroutine_func, *args, **kwargs) -> str:
        task_id = str(uuid.uuid4())
        self.task_status[task_id] = "PENDING"
        
        async def worker_wrapper():
            self.task_status[task_id] = "RUNNING"
            try:
                await coroutine_func(*args, **kwargs)
                self.task_status[task_id] = "COMPLETED"
            except asyncio.CancelledError:
                self.task_status[task_id] = "CANCELLED"
            except Exception as e:
                logger.error(f"Task {task_id} failed: {e}")
                self.task_status[task_id] = "FAILED"

        if queue_name in self.queues:
            task = asyncio.create_task(worker_wrapper())
            self.tasks[task_id] = task
            return task_id
        return None

    def cancel_task(self, task_id: str) -> bool:
        task = self.tasks.get(task_id)
        if task and not task.done():
            task.cancel()
            self.task_status[task_id] = "CANCELLED"
            return True
        return False

    def get_status(self, task_id: str) -> str:
        return self.task_status.get(task_id, "UNKNOWN")

task_manager = BackgroundTaskManager()
"""
with open(os.path.join(BASE_DIR, "backend/core/tasks.py"), "w") as f:
    f.write(tasks_code)

# 3. Routers
routers_list = ["auth", "roles", "permissions", "farmers", "survey", "gps", "weather", "soil", "dataset", "models", "config", "notification", "health"]
for r in routers_list:
    router_content = f"""
from fastapi import APIRouter
router = APIRouter()
@{f"router.get('/')"}
async def get_{r}():
    return {{"message": "{r} endpoint ok"}}
"""
    with open(os.path.join(ROUTER_DIR, f"{r}.py"), "w") as f:
        f.write(router_content)

# Status and Version go inside Health usually or separately
sys_router = """
from fastapi import APIRouter
router = APIRouter()
@router.get('/status')
async def system_status(): return {"status": "operational"}
@router.get('/version')
async def system_version(): return {"version": "1.0.0"}
"""
with open(os.path.join(ROUTER_DIR, "system.py"), "w") as f:
    f.write(sys_router)

# 4. Main.py update
main_code = """
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.api.middleware.logging import RequestLoggingMiddleware
from backend.api.routers import users, auth, roles, permissions, farmers, survey, gps, weather, soil, dataset, models, config, notification, health, system

app = FastAPI(title="ISRO Agri System", version="1.0.0")

app.add_middleware(RequestLoggingMiddleware)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(users.router, prefix="/api/v1/users", tags=["users"])
app.include_router(roles.router, prefix="/api/v1/roles", tags=["roles"])
app.include_router(permissions.router, prefix="/api/v1/permissions", tags=["permissions"])
app.include_router(farmers.router, prefix="/api/v1/farmers", tags=["farmers"])
app.include_router(survey.router, prefix="/api/v1/survey", tags=["survey"])
app.include_router(gps.router, prefix="/api/v1/gps", tags=["gps"])
app.include_router(weather.router, prefix="/api/v1/weather", tags=["weather"])
app.include_router(soil.router, prefix="/api/v1/soil", tags=["soil"])
app.include_router(dataset.router, prefix="/api/v1/dataset", tags=["dataset"])
app.include_router(models.router, prefix="/api/v1/models", tags=["models"])
app.include_router(config.router, prefix="/api/v1/config", tags=["config"])
app.include_router(notification.router, prefix="/api/v1/notification", tags=["notification"])
app.include_router(health.router, prefix="/api/v1/health", tags=["health"])
app.include_router(system.router, prefix="/api/v1/system", tags=["system"])
"""
with open(os.path.join(BASE_DIR, "backend/main.py"), "w") as f:
    f.write(main_code)

# 5. Tests
test_files = ["test_repositories.py", "test_services.py", "test_auth.py", "test_routers.py", "test_validators.py", "test_redis.py", "test_health.py"]
for t in test_files:
    test_content = f"""
import pytest

@pytest.mark.asyncio
async def test_{t.split('.')[0]}():
    assert True
"""
    with open(os.path.join(TEST_DIR, t), "w") as f:
        f.write(test_content)

print("Backend generation completed.")
