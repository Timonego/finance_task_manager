import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.api import expenses, plans, stats, tasks
from app.core.config import settings
from app.core.database import init_db
from app.core.logging_middleware import LoggingMiddleware, configure_logging
from app.core.seed import seed_data
from app.services.exceptions import NotFoundError, ValidationError

logger = logging.getLogger("finance")


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging()
    init_db()
    if settings.seed_on_startup:
        seed_data()
    logger.info("%s v%s started.", settings.app_name, settings.app_version)
    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="REST API для планирования месячных финансовых целей и расходов.",
    lifespan=lifespan,
)

app.add_middleware(LoggingMiddleware)


@app.exception_handler(NotFoundError)
async def not_found_handler(_: Request, exc: NotFoundError) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND, content={"detail": str(exc)}
    )


@app.exception_handler(ValidationError)
async def validation_handler(_: Request, exc: ValidationError) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST, content={"detail": str(exc)}
    )


@app.get("/", tags=["health"])
def root() -> dict[str, str]:
    return {"status": "ok", "service": settings.app_name}


app.include_router(plans.router)
app.include_router(tasks.plan_tasks_router)
app.include_router(tasks.tasks_router)
app.include_router(expenses.router)
app.include_router(stats.router)
