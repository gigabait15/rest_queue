import logging
from typing import Any, Generic, Type, TypeVar

from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import DeclarativeBase

logger = logging.getLogger(__name__)


class Base(DeclarativeBase):
    pass


ModelType = TypeVar("ModelType", bound=Base)
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)


class CRUDBase(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    """
    Базовый класс для CRUD операций с моделями базы данных.

    Предоставляет стандартные методы для создания, чтения, обновления и удаления записей.
    """

    def __init__(self, model: Type[ModelType]):
        """
        Инициализирует CRUD оператор для указанной модели.

        Args:
            model: Класс модели SQLAlchemy
        """
        self.model = model

    async def get_by_id(self, db: AsyncSession, id: Any) -> ModelType | None:
        """
        Получает запись по ID.

        Args:
            db: Асинхронная сессия базы данных
            id: Идентификатор записи

        Returns:
            Экземпляр модели или None, если запись не найдена
        """
        logger.debug("Fetching %s by id=%s", self.model.__name__, id)
        result = await db.get(self.model, id)
        if result is None:
            logger.warning("%s with id=%s not found", self.model.__name__, id)
            return None
        return result

    async def get_all(
        self,
        db: AsyncSession,
        *,
        skip: int = 0,
        limit: int = 100,
    ) -> list[ModelType]:
        """
        Получает список записей с пагинацией.

        Args:
            db: Асинхронная сессия базы данных
            skip: Количество записей для пропуска (offset)
            limit: Максимальное количество записей для возврата

        Returns:
            Список экземпляров модели
        """
        logger.debug(
            "Fetching %s list (skip=%d, limit=%d)",
            self.model.__name__,
            skip,
            limit,
        )
        stmt = select(self.model).offset(skip).limit(limit)
        result = await db.execute(stmt)
        items = list(result.scalars().all())
        logger.debug("Fetched %d %s records", len(items), self.model.__name__)
        return items

    async def create(self, db: AsyncSession, *, obj_in: CreateSchemaType) -> ModelType:
        """
        Создает новую запись в базе данных.

        Args:
            db: Асинхронная сессия базы данных
            obj_in: Pydantic схема с данными для создания

        Returns:
            Созданный экземпляр модели с присвоенным ID
        """
        logger.info("Creating %s", self.model.__name__)
        obj_data = obj_in.model_dump()
        db_obj = self.model(**obj_data)
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        logger.info(
            "Created %s with id=%s", self.model.__name__, getattr(db_obj, "id", "?")
        )
        return db_obj

    async def update(
        self,
        db: AsyncSession,
        *,
        id: Any,
        obj_in: UpdateSchemaType | dict[str, Any],
    ) -> ModelType | None:
        """
        Обновляет существующую запись в базе данных.

        Args:
            db: Асинхронная сессия базы данных
            id: Идентификатор записи для обновления
            obj_in: Pydantic схема или словарь с данными для обновления

        Returns:
            Обновленный экземпляр модели или None, если запись не найдена
        """
        logger.info("Updating %s id=%s", self.model.__name__, id)
        db_obj = await self.get_by_id(db, id)
        if db_obj is None:
            logger.warning("Update failed: %s id=%s not found", self.model.__name__, id)
            return None

        if isinstance(obj_in, dict):
            update_data = obj_in
        else:
            update_data = obj_in.model_dump(exclude_unset=True)

        logger.debug("Updating fields: %s", list(update_data.keys()))
        for field, value in update_data.items():
            if hasattr(db_obj, field):
                setattr(db_obj, field, value)

        await db.commit()
        await db.refresh(db_obj)
        logger.info("Updated %s id=%s", self.model.__name__, id)
        return db_obj

    async def delete(self, db: AsyncSession, *, id: Any) -> ModelType | None:
        """
        Удаляет запись из базы данных.

        Args:
            db: Асинхронная сессия базы данных
            id: Идентификатор записи для удаления

        Returns:
            Удаленный экземпляр модели или None, если запись не найдена
        """
        logger.info("Deleting %s id=%s", self.model.__name__, id)
        db_obj = await self.get_by_id(db, id)
        if db_obj is None:
            logger.warning("Delete failed: %s id=%s not found", self.model.__name__, id)
            return None

        await db.delete(db_obj)
        await db.commit()
        logger.info("Deleted %s id=%s", self.model.__name__, id)
        return db_obj
