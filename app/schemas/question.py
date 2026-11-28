"""Question schemas."""

from pydantic import BaseModel, ConfigDict

from app.schemas.option import OptionCreate, OptionOut


class QuestionCreate(BaseModel):
    text: str
    order_index: int = 0
    options: list[OptionCreate]


class QuestionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    text: str
    order_index: int
    options: list[OptionOut]
