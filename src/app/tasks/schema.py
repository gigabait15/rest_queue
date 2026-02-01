from datetime import datetime
from typing import Any

from pydantic import Field, field_validator

from src.app.tasks.model import TaskStatus
from src.core.config.schema import BaseCreateSchema, BaseReadSchema, BaseUpdateSchema


class ICreate(BaseCreateSchema):
    payload: dict[str, Any] = Field(..., description="The payload of the task")


class IRead(BaseReadSchema):
    payload: dict[str, Any] = Field(..., description="The payload of the task")
    status: TaskStatus = Field(..., description="The status of the task")
    result: str | None = Field(default=None, description="The result of the task")
    created_at: datetime = Field(..., description="The creation time of the task")
    updated_at: datetime | None = Field(
        default=None, description="The update time of the task"
    )
    deleted_at: datetime | None = Field(
        default=None, description="The deletion time of the task"
    )

    @field_validator("status", mode="before")
    @classmethod
    def convert_status_to_enum(cls, v: Any) -> TaskStatus:
        if isinstance(v, TaskStatus):
            return v
        if isinstance(v, str):
            return TaskStatus(v)
        return v


class IUpdate(BaseUpdateSchema):
    payload: dict[str, Any] | None = Field(..., description="The payload of the task")
    status: TaskStatus = Field(..., description="The status of the task")
    result: str | None = Field(default=None, description="The result of the task")
    updated_at: datetime | None = Field(
        default=None, description="The update time of the task"
    )
    deleted_at: datetime | None = Field(
        default=None, description="The deletion time of the task"
    )
