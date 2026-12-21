from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class TourBase(BaseModel):
    title: str = Field(min_length=3, max_length=100)
    description: str = Field(default="", max_length=2000)
    price: float = Field(gt=0)
    country: str = Field(min_length=2, max_length=50)
    direction: Literal["kz", "abroad"]
    days: int = Field(default=1, ge=1, le=60)
    image_url: Optional[str] = None


class TourCreate(TourBase):
    pass


class TourRead(TourBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
