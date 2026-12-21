from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.order import CartItem
from app.models.tour import Tour
from app.models.user import User
from app.schemas.order import CartAdd, CartItemRead, CartUpdate
from app.security import get_current_user

router = APIRouter(prefix="/cart", tags=["cart"])


@router.post("/", response_model=CartItemRead, status_code=201)
def add_to_cart(
    data: CartAdd,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if db.get(Tour, data.tour_id) is None:
        raise HTTPException(status_code=404, detail="Тур табылмады")
    item = (
        db.query(CartItem)
        .filter(CartItem.user_id == user.id, CartItem.tour_id == data.tour_id)
        .first()
    )
    if item:
        item.quantity = min(item.quantity + data.quantity, 10)
    else:
        item = CartItem(user_id=user.id, tour_id=data.tour_id, quantity=data.quantity)
        db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.get("/", response_model=list[CartItemRead])
def get_cart(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(CartItem).filter(CartItem.user_id == user.id).all()


@router.put("/{item_id}", response_model=CartItemRead)
def update_cart_item(
    item_id: int,
    data: CartUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = (
        db.query(CartItem)
        .filter(CartItem.id == item_id, CartItem.user_id == user.id)
        .first()
    )
    if item is None:
        raise HTTPException(status_code=404, detail="Себет жолы табылмады")
    item.quantity = data.quantity
    db.commit()
    db.refresh(item)
    return item


@router.delete("/{item_id}")
def delete_cart_item(
    item_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = (
        db.query(CartItem)
        .filter(CartItem.id == item_id, CartItem.user_id == user.id)
        .first()
    )
    if item is None:
        raise HTTPException(status_code=404, detail="Себет жолы табылмады")
    db.delete(item)
    db.commit()
    return {"detail": "Себеттен жойылды"}
