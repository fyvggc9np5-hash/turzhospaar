from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.tour import TourRead


class CartAdd(BaseModel):
    tour_id: int = Field(gt=0)
    quantity: int = Field(default=1, ge=1, le=10)


class CartUpdate(BaseModel):
    quantity: int = Field(ge=1, le=10)


class CartItemRead(BaseModel):
    id: int
    tour_id: int
    quantity: int
    tour: TourRead

    model_config = ConfigDict(from_attributes=True)


class OrderItemRead(BaseModel):
    tour_id: int
    quantity: int
    price: float

    model_config = ConfigDict(from_attributes=True)


class OrderRead(BaseModel):
    id: int
    total: float
    created_at: datetime
    items: list[OrderItemRead]

    model_config = ConfigDict(from_attributes=True)
