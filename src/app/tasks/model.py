from enum import Enum

from sqlalchemy import Column, String
from sqlalchemy.dialects.postgresql import JSONB

from src.core.database.model import Base, BaseIDModel

all = (
    "Task",
    "TaskStatus",
)


class TaskStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    DONE = "done"
    FAILED = "failed"


class TaskBase:
    pass


class Task(BaseIDModel, TaskBase, Base):
    __tablename__ = "tasks"

    payload = Column(JSONB, nullable=False)
    status = Column(String, nullable=False, default=TaskStatus.PENDING.value)
    result = Column(String, nullable=True)
