from pydantic import BaseModel, Field


class HealthCheckResponse(BaseModel):
    status_code: int = Field(200, description="HTTP status code")
    detail: str = Field("ok", description="Response detail")
    result: str = Field("working", description="Result of the health check")


class HealthCheckResponseDB(BaseModel):
    response: bool = Field(..., description="Database connection status")


class HealthCheckResponseRedis(BaseModel):
    response: bool = Field(..., description="Redis connection status")
