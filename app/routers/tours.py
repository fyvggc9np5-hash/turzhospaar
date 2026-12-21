from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.order import CartItem
from app.models.tour import Tour
from app.schemas.tour import TourCreate, TourRead
from app.security import require_admin

router = APIRouter(prefix="/tours", tags=["tours"])


@router.get("/", response_model=list[TourRead])
def list_tours(
    search: Optional[str] = None,
    direction: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(12, ge=1, le=50),
    db: Session = Depends(get_db),
):
    query = db.query(Tour)
    if direction:
        query = query.filter(Tour.direction == direction)
    if min_price is not None:
        query = query.filter(Tour.price >= min_price)
    if max_price is not None:
        query = query.filter(Tour.price <= max_price)
    tours = query.order_by(Tour.id).all()
    if search:
        # SQLite кириллицада регистрді ескермейді, сондықтан Python-да іздейміз
        tours = [t for t in tours if search.lower() in t.title.lower()]
    return tours[skip : skip + limit]


@router.get("/{tour_id}", response_model=TourRead)
def get_tour(tour_id: int, db: Session = Depends(get_db)):
    tour = db.get(Tour, tour_id)
    if tour is None:
        raise HTTPException(status_code=404, detail="Тур табылмады")
    return tour


@router.post("/", response_model=TourRead, status_code=201, dependencies=[Depends(require_admin)])
def create_tour(data: TourCreate, db: Session = Depends(get_db)):
    tour = Tour(**data.model_dump())
    db.add(tour)
    db.commit()
    db.refresh(tour)
    return tour


@router.put("/{tour_id}", response_model=TourRead, dependencies=[Depends(require_admin)])
def update_tour(tour_id: int, data: TourCreate, db: Session = Depends(get_db)):
    tour = db.get(Tour, tour_id)
    if tour is None:
        raise HTTPException(status_code=404, detail="Тур табылмады")
    for field, value in data.model_dump().items():
        setattr(tour, field, value)
    db.commit()
    db.refresh(tour)
    return tour


@router.delete("/{tour_id}", dependencies=[Depends(require_admin)])
def delete_tour(tour_id: int, db: Session = Depends(get_db)):
    tour = db.get(Tour, tour_id)
    if tour is None:
        raise HTTPException(status_code=404, detail="Тур табылмады")
    db.query(CartItem).filter(CartItem.tour_id == tour_id).delete()
    db.delete(tour)
    db.commit()
    return {"detail": "Тур жойылды"}
