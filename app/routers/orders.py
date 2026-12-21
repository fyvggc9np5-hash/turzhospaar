from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.order import CartItem, Order, OrderItem
from app.models.user import User
from app.schemas.order import OrderRead
from app.security import get_current_user

router = APIRouter(prefix="/orders", tags=["orders"])


@router.post("/", response_model=OrderRead, status_code=201)
def create_order(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    cart = db.query(CartItem).filter(CartItem.user_id == user.id).all()
    if not cart:
        raise HTTPException(status_code=400, detail="Себет бос")

    total = sum(item.tour.price * item.quantity for item in cart)
    order = Order(user_id=user.id, total=total)
    db.add(order)
    db.flush()  # order.id алу үшін

    for item in cart:
        db.add(
            OrderItem(
                order_id=order.id,
                tour_id=item.tour_id,
                quantity=item.quantity,
                price=item.tour.price,
            )
        )
        db.delete(item)  # тапсырыстан кейін себет тазаланады
    db.commit()
    db.refresh(order)
    return order


@router.get("/", response_model=list[OrderRead])
def my_orders(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return (
        db.query(Order)
        .filter(Order.user_id == user.id)
        .order_by(Order.id.desc())
        .all()
    )
