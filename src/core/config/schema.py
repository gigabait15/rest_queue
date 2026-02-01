from datetime import datetime
from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict

__all__ = (
    "BaseSchema",
    "BaseCreateSchema",
    "BaseUpdateSchema",
    "BaseReadSchema",
    "ResponseSchema",
    "ResponseListSchema",
)

T = TypeVar("T")


class BaseSchema(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        str_strip_whitespace=True,
        strict=True,
    )


class BaseCreateSchema(BaseSchema):
    pass


class BaseUpdateSchema(BaseSchema):
    model_config = ConfigDict(
        from_attributes=True,
        str_strip_whitespace=True,
        strict=True,
        extra="forbid",
    )

    def get_update_dict(self) -> dict:
        return self.model_dump(exclude_unset=True)


class BaseReadSchema(BaseSchema):
    id: int
    created_at: datetime
    updated_at: datetime | None = None
    deleted_at: datetime | None = None


class ResponseSchema(BaseModel, Generic[T]):
    data: T


class ResponseListSchema(BaseModel, Generic[T]):
    data: list[T]
