"""Option schemas.

``OptionOut`` intentionally omits ``is_correct``: the answer key must never be
leaked to clients.
"""

from pydantic import BaseModel, ConfigDict


class OptionCreate(BaseModel):
    text: str
    is_correct: bool = False
    order_index: int = 0


class OptionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    text: str
    order_index: int
