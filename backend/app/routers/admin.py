"""Admin-only oversight endpoints."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import require_roles
from app.models import Order, Role, Service, User
from app.schemas import OrderOut, UserOut

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/users", response_model=list[UserOut])
def all_users(db: Session = Depends(get_db),
              _: User = Depends(require_roles(Role.admin))):
    return db.query(User).order_by(User.created_at.desc()).all()


@router.get("/orders", response_model=list[OrderOut])
def all_orders(db: Session = Depends(get_db),
               _: User = Depends(require_roles(Role.admin))):
    return db.query(Order).order_by(Order.created_at.desc()).all()


@router.get("/stats")
def stats(db: Session = Depends(get_db),
          _: User = Depends(require_roles(Role.admin))):
    paid = db.query(Order).filter(Order.status == "paid").all()
    return {
        "users": db.query(User).count(),
        "vendors": db.query(User).filter(User.role == Role.vendor).count(),
        "services": db.query(Service).count(),
        "orders": db.query(Order).count(),
        "revenue": round(sum(o.amount for o in paid), 2),
    }
