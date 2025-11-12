import logging
from contextlib import asynccontextmanager

import uvicorn
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.app_config import app_settings
from app.routers import (
    health_router,
    users_router,
    auth_router,
    company_router,
    membership_router,
    quiz_router,
    play_quiz_router,
    notification_router,
    import_router,
)

scheduler = AsyncIOScheduler()


@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler.start()
    yield
    scheduler.shutdown()


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=app_settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router=health_router)
app.include_router(router=users_router)
app.include_router(router=auth_router)
app.include_router(router=company_router)
app.include_router(router=membership_router)
app.include_router(router=quiz_router)
app.include_router(router=play_quiz_router)
app.include_router(router=notification_router)
app.include_router(router=import_router)


if __name__ == "__main__":
    config = uvicorn.Config(
        app, host=app_settings.host, port=app_settings.port, reload=app_settings.reload
    )
    server = uvicorn.Server(config)
    server.run()
    logging.info("Server started")
