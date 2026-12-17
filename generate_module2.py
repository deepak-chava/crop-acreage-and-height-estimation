import os

BASE_DIR = r"c:\Crop_Monitoring_System\crop acreage and height\ISRO_NRSC_Agri_Monitoring"

DIRS = [
    "backend/services",
    "backend/core",
    "backend/api/dependencies",
    "backend/api/middleware",
    "backend/api/routers",
    "backend/utils",
    "tests/backend",
]

for d in DIRS:
    os.makedirs(os.path.join(BASE_DIR, d), exist_ok=True)

# 1. Services
services_base = """
from typing import TypeVar, Generic, Type, Any, Sequence
from uuid import UUID
from backend.repositories.base import BaseRepository

T = TypeVar("T")

class BaseService(Generic[T]):
    def __init__(self, repository: BaseRepository[T]):
        self.repository = repository

    async def get_by_id(self, id: UUID) -> T | None:
        return await self.repository.get_by_id(id)

    async def get_all(self, skip: int = 0, limit: int = 100) -> Sequence[T]:
        return await self.repository.get_all(skip=skip, limit=limit)

    async def create(self, obj_in: dict[str, Any]) -> T:
        return await self.repository.create(obj_in)

    async def update(self, id: UUID, obj_in: dict[str, Any]) -> T:
        return await self.repository.update(id, obj_in)

    async def soft_delete(self, id: UUID) -> bool:
        return await self.repository.soft_delete(id)
"""
with open(os.path.join(BASE_DIR, "backend/services/base.py"), "w") as f: f.write(services_base)

services_registry = """
from backend.services.base import BaseService
from backend.repositories.registry import *

class UserService(BaseService[User]):
    def __init__(self, repo: UserRepository): super().__init__(repo)

class RoleService(BaseService[Role]):
    def __init__(self, repo: RoleRepository): super().__init__(repo)

class PermissionService(BaseService[Permission]):
    def __init__(self, repo: PermissionRepository): super().__init__(repo)

class FarmerService(BaseService[Farmer]):
    def __init__(self, repo: FarmerRepository): super().__init__(repo)

class SurveyService(BaseService[SurveyRecord]):
    def __init__(self, repo: SurveyRepository): super().__init__(repo)

class GPSService(BaseService[GPSPhoto]):
    def __init__(self, repo: GPSPhotoRepository): super().__init__(repo)

class PredictionService(BaseService[Prediction]):
    def __init__(self, repo: PredictionRepository): super().__init__(repo)

class WeatherService(BaseService[Weather]):
    def __init__(self, repo: WeatherRepository): super().__init__(repo)

class SoilService(BaseService[SoilProfile]):
    def __init__(self, repo: SoilRepository): super().__init__(repo)

class GISService(BaseService[GISLayer]):
    def __init__(self, repo: GISRepository): super().__init__(repo)

class DatasetService(BaseService[DatasetRegistry]):
    def __init__(self, repo: DatasetRepository): super().__init__(repo)

class ModelService(BaseService[ModelRegistry]):
    def __init__(self, repo: ModelRepository): super().__init__(repo)

class ReportService(BaseService[Report]):
    def __init__(self, repo: ReportRepository): super().__init__(repo)

class ConfigurationService(BaseService[Configuration]):
    def __init__(self, repo: ConfigurationRepository): super().__init__(repo)

class NotificationService(BaseService[Notification]):
    def __init__(self, repo: NotificationRepository): super().__init__(repo)

class HealthService:
    def check_health(self): return {"status": "ok"}
"""
with open(os.path.join(BASE_DIR, "backend/services/registry.py"), "w") as f: f.write(services_registry)

# 2. Security
security_py = """
from datetime import datetime, timedelta, timezone
from typing import Any
from jose import jwt
from passlib.context import CryptContext
from backend.core.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def create_access_token(subject: str | Any, expires_delta: timedelta = None) -> str:
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode = {"exp": expire, "sub": str(subject)}
    encoded_jwt = jwt.encode(to_encode, "SECRET_KEY", algorithm="HS256")
    return encoded_jwt
"""
with open(os.path.join(BASE_DIR, "backend/core/security.py"), "w") as f: f.write(security_py)

# 3. Redis
redis_py = """
class CacheManager:
    def __init__(self): self.is_connected = True
    async def get(self, key): return None
    async def set(self, key, value, ttl=3600): pass
    async def delete(self, key): pass
    async def health_check(self): return self.is_connected
    async def statistics(self): return {"keys": 0}
cache_manager = CacheManager()
"""
with open(os.path.join(BASE_DIR, "backend/core/redis.py"), "w") as f: f.write(redis_py)

# 4. Tasks
tasks_py = """
class BackgroundTaskManager:
    def __init__(self):
        self.queues = {"report": [], "dataset": [], "notification": []}
    async def add_task(self, queue_name: str, task: dict):
        if queue_name in self.queues:
            self.queues[queue_name].append(task)
task_manager = BackgroundTaskManager()
"""
with open(os.path.join(BASE_DIR, "backend/core/tasks.py"), "w") as f: f.write(tasks_py)

# 5. Dependencies
deps_auth = """
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from backend.core.security import verify_password
from uuid import UUID

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

async def get_current_user(token: str = Depends(oauth2_scheme)):
    # Dummy implementation for structure
    return {"id": "123e4567-e89b-12d3-a456-426614174000", "email": "test@test.com", "roles": ["Administrator"]}

def require_role(required_role: str):
    async def role_checker(current_user = Depends(get_current_user)):
        if required_role not in current_user.get("roles", []):
            raise HTTPException(status_code=403, detail="Forbidden")
        return current_user
    return role_checker

async def get_current_admin(user = Depends(require_role("Administrator"))): return user
async def get_current_researcher(user = Depends(require_role("Researcher"))): return user
"""
with open(os.path.join(BASE_DIR, "backend/api/dependencies/auth.py"), "w") as f: f.write(deps_auth)

deps_services = """
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database.session import get_db
from backend.repositories.registry import *
from backend.services.registry import *

def get_user_repo(db: AsyncSession = Depends(get_db)): return UserRepository(db)
def get_user_service(repo: UserRepository = Depends(get_user_repo)): return UserService(repo)
"""
with open(os.path.join(BASE_DIR, "backend/api/dependencies/services.py"), "w") as f: f.write(deps_services)

# 6. Middleware
mid_py = """
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
import time
import uuid

class RequestLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request_id = str(uuid.uuid4())
        start_time = time.time()
        response = await call_next(request)
        process_time = time.time() - start_time
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time"] = str(process_time)
        return response
"""
with open(os.path.join(BASE_DIR, "backend/api/middleware/logging.py"), "w") as f: f.write(mid_py)

# 7. Validators
val_py = """
import re
from uuid import UUID
def validate_coordinate(lat: float, lon: float) -> bool:
    return -90 <= lat <= 90 and -180 <= lon <= 180
def validate_uuid(val: str) -> bool:
    try:
        UUID(val)
        return True
    except ValueError:
        return False
"""
with open(os.path.join(BASE_DIR, "backend/utils/validators.py"), "w") as f: f.write(val_py)

# 8. Routers
router_py = """
from fastapi import APIRouter, Depends
from backend.api.dependencies.services import get_user_service

router = APIRouter()

@router.get("/")
async def get_users():
    return {"message": "Users"}
"""
with open(os.path.join(BASE_DIR, "backend/api/routers/users.py"), "w") as f: f.write(router_py)

# Main
main_py = """
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.api.middleware.logging import RequestLoggingMiddleware
from backend.api.routers import users

app = FastAPI(title="ISRO Agri System", version="1.0.0")

app.add_middleware(RequestLoggingMiddleware)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

app.include_router(users.router, prefix="/api/v1/users", tags=["users"])
"""
with open(os.path.join(BASE_DIR, "backend/main.py"), "w") as f: f.write(main_py)

# Tests
test_py = """
def test_placeholder():
    assert True
"""
with open(os.path.join(BASE_DIR, "tests/backend/test_basic.py"), "w") as f: f.write(test_py)

print("Scaffolding complete.")
