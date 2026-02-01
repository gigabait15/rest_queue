import logging
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from src.api.v1.task import router
from src.core.database.init_db import ensure_db_exists
from src.core.database.session import engine
from src.core.queue.init_queue import QueueManager

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Управление жизненным циклом приложения FastAPI.

    При запуске:
    - Проверяет и создает базу данных если необходимо
    - Подключается к RabbitMQ и создает очередь "tasks"
    - Сохраняет QueueManager в app.state.queue

    При остановке:
    - Закрывает соединение с RabbitMQ
    - Освобождает ресурсы базы данных
    """
    ensure_db_exists()
    try:
        qm = QueueManager()
        qm.connect()
        qm.declare_queue("tasks")

        app.state.queue = qm
        logger.info("RabbitMQ connected")

    except Exception as e:
        logger.warning(f"RabbitMQ not connected: {e}")
        app.state.queue = None

    yield

    if app.state.queue:
        app.state.queue.close()

    await engine.dispose()


app = FastAPI(
    lifespan=lifespan,
    title="Rest Queue",
    description="API for managing tasks",
    version="1.0.0",
    docs_url="/api/v1/docs",
    redoc_url="/api/v1/redoc",
)

app.include_router(router, prefix="/api/v1", tags=["v1"])

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
