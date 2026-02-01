import asyncio
import logging

from src.app.tasks.crud import crud
from src.app.tasks.model import TaskStatus
from src.core.database.session import async_session_maker


async def process_task(data: dict) -> None:
    """
    Обрабатывает задачу из очереди RabbitMQ.

    Имитирует обработку задачи (ожидание 10 секунд), затем обновляет
    статус задачи в базе данных на PROCESSING и устанавливает результат.

    Args:
        data: Словарь с данными задачи, должен содержать ключ 'id'

    Raises:
        KeyError: Если в data отсутствует ключ 'id'
        Exception: При ошибке обновления задачи в БД
    """
    logging.info(f"Processing task {data['id']}")

    async with async_session_maker() as db:
        await crud.update(
            db=db,
            id=data["id"],
            obj_in={"status": TaskStatus.PROCESSING, "result": "processed"},
        )
    logging.info(f"Task {data['id']} processing started")

    await asyncio.sleep(10)

    async with async_session_maker() as db:
        await crud.update(
            db=db,
            id=data["id"],
            obj_in={"status": TaskStatus.DONE, "result": "processed"},
        )
    logging.info(f"Task {data['id']} done")
