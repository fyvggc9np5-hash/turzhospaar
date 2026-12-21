from sqlalchemy import Column, Float, Integer, String, Text

from app.database import Base


class Tour(Base):
    __tablename__ = "tours"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, default="")
    price = Column(Float, nullable=False)
    country = Column(String, nullable=False)
    direction = Column(String, nullable=False)  # kz немесе abroad
    days = Column(Integer, default=1)
    image_url = Column(String, nullable=True)
