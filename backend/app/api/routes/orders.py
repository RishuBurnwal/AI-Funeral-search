from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.models.schemas import OrderCreate, OrderRead
from app.crm.factory import get_crm_adapter
from app.db.models import Order, OrderStatus
from app.db.session import get_db
from app.queue.service import create_task_for_order, is_funeral_location


router = APIRouter(prefix="/orders", tags=["orders"])
crm = get_crm_adapter()


@router.post("", response_model=OrderRead, status_code=status.HTTP_201_CREATED)
def create_order(payload: OrderCreate, db: Session = Depends(get_db)) -> Order:
    order = Order(
        first_name=payload.first_name,
        last_name=payload.last_name,
        city=payload.city,
        state=payload.state,
        zip=payload.zip,
        phone=payload.phone,
        location_type=payload.location_type,
        funeral_home_name=payload.funeral_home_name,
        delivery_address=payload.delivery_address,
        status=OrderStatus.PENDING,
    )

    db.add(order)
    db.flush()

    if is_funeral_location(order.location_type):
        create_task_for_order(db, order)

    db.commit()
    db.refresh(order)

    try:
        crm.upsert_task(order_id=order.id, status=order.status, funeral_data=None)
    except Exception:
        # Order processing should not fail if CRM sync is temporarily unavailable.
        pass

    return order


@router.get("", response_model=list[OrderRead])
def list_orders(db: Session = Depends(get_db)) -> list[Order]:
    return db.query(Order).order_by(Order.created_at.desc()).all()


@router.get("/{order_id}", response_model=OrderRead)
def get_order(order_id: str, db: Session = Depends(get_db)) -> Order:
    order = db.query(Order).filter(Order.id == order_id).one_or_none()
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    return order
