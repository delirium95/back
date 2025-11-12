from fastapi import APIRouter, status, Depends
from redis.asyncio import Redis
from sqlalchemy import text

from app.db import UnitOfWork
from app.db.redis_client import get_redis_dependency
from app.schemas import (
    HealthCheckResponse,
    HealthCheckResponseDB,
    HealthCheckResponseRedis,
)

router = APIRouter(
    prefix="/health-check",
    tags=["Health"],
)


@router.get(
    "/",
    response_model=HealthCheckResponse,
    status_code=status.HTTP_200_OK,
    description="Check health of the application",
)
async def check_health() -> HealthCheckResponse:
    return HealthCheckResponse()


@router.get(
    path="/redis",
    response_model=HealthCheckResponseRedis,
    status_code=status.HTTP_200_OK,
    description="Check health of the redis connection",
)
async def check_redis_connection(
    redis_client: Redis = Depends(get_redis_dependency),
) -> HealthCheckResponseRedis:
    try:
        is_connected = await redis_client.ping()
        redis_client.set
        return HealthCheckResponseRedis(response=is_connected)
    except Exception as e:
        return HealthCheckResponseRedis(response=False)


@router.get(
    path="/db",
    response_model=HealthCheckResponseDB,
    status_code=status.HTTP_200_OK,
    description="Check health of the database connection",
)
async def check_db_connection() -> HealthCheckResponseDB:
    async with UnitOfWork() as uow:
        result = await uow.session.execute(text("SELECT 1"))
        scalar_result = result.scalar()
        return HealthCheckResponseDB(response=scalar_result == 1)
