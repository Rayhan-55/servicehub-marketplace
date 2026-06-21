"""Checkout, mock payment, and an end-user's order history."""
import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import require_roles
from app.models import Order, OrderStatus, Role, Service, Transaction, User
from app.schemas import CheckoutInput, OrderOut

router = APIRouter(prefix="/orders", tags=["orders"])


def simulate_payment(card_number: str, amount: float) -> tuple[str, str]:
    """
    Mock sandbox gateway. Deterministic so demos are reproducible:
      * a card number ending in an even digit -> success
      * ending in an odd digit               -> failed
    Returns (status, reference).
    """
    ref = "SBX-" + uuid.uuid4().hex[:12].upper()
    last = card_number.strip()[-1]
    status = "success" if (last.isdigit() and int(last) % 2 == 0) else "failed"
    return status, ref


@router.post("/checkout", response_model=OrderOut, status_code=201)
def checkout(payload: CheckoutInput, db: Session = Depends(get_db),
             user: User = Depends(require_roles(Role.user))):
    svc = db.get(Service, payload.service_id)
    if not svc or not svc.is_active:
        raise HTTPException(404, "Service not available")

    order = Order(user_id=user.id, service_id=svc.id, vendor_id=svc.vendor_id,
                  amount=svc.price, status=OrderStatus.pending)
    db.add(order); db.flush()

    pay_status, ref = simulate_payment(payload.card_number, svc.price)
    txn = Transaction(order_id=order.id, provider="sandbox", reference=ref,
                      status=pay_status, amount=svc.price)
    db.add(txn)

    if pay_status == "success":
        order.status = OrderStatus.paid
        db.commit(); db.refresh(order)
        return order

    order.status = OrderStatus.cancelled
    db.commit()
    raise HTTPException(402, f"Payment failed (ref {ref}). Try a card ending in an even digit.")


@router.get("/me", response_model=list[OrderOut])
def my_orders(db: Session = Depends(get_db),
              user: User = Depends(require_roles(Role.user))):
    return (db.query(Order).filter(Order.user_id == user.id)
            .order_by(Order.created_at.desc()).all())
