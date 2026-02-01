import logging

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from src.app.tasks.crud import crud
from src.app.tasks.schema import ICreate, IRead
from src.core.config.schema import ResponseSchema
from src.core.database.session import get_async_session

router = APIRouter()


@router.post("/tasks", response_model=ResponseSchema[IRead])
async def create_task(
    task: ICreate,
    request: Request,
    session: AsyncSession = Depends(get_async_session),
):
    """
    Создает новую задачу и отправляет её в очередь RabbitMQ для обработки.

    Args:
        task: Данные задачи (ICreate) с payload
        request: Объект запроса FastAPI для доступа к app.state
        session: Асинхронная сессия базы данных

    Returns:
        ResponseSchema[IRead]: Созданная задача с присвоенным ID и статусом

    Raises:
        HTTPException: При ошибке создания задачи в БД
    """
    data = await crud.create(session, obj_in=task)
    read_data = IRead.model_validate(data)

    qm = request.app.state.queue
    if qm:
        try:
            qm.publish(queue="tasks", message=read_data.model_dump_json())
        except Exception as e:
            logging.warning(f"RabbitMQ error: {e}")

    return ResponseSchema[IRead](data=read_data)
