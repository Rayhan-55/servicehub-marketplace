"""Vendor dashboard endpoints."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import require_roles
from app.models import Order, Role, Service, User, VendorProfile
from app.schemas import OrderOut, ServiceOut, VendorOut

router = APIRouter(prefix="/vendor", tags=["vendor"])


def _profile(user: User, db: Session) -> VendorProfile:
    vp = db.query(VendorProfile).filter(VendorProfile.user_id == user.id).first()
    if not vp:
        raise HTTPException(400, "Vendor profile missing")
    return vp


@router.get("/me", response_model=VendorOut)
def my_profile(db: Session = Depends(get_db),
               user: User = Depends(require_roles(Role.vendor))):
    return _profile(user, db)


@router.get("/services", response_model=list[ServiceOut])
def my_services(db: Session = Depends(get_db),
                user: User = Depends(require_roles(Role.vendor))):
    vp = _profile(user, db)
    return (db.query(Service).filter(Service.vendor_id == vp.id)
            .order_by(Service.created_at.desc()).all())


@router.get("/jobs", response_model=list[OrderOut])
def received_jobs(db: Session = Depends(get_db),
                  user: User = Depends(require_roles(Role.vendor))):
    """Orders placed against this vendor's services."""
    vp = _profile(user, db)
    return (db.query(Order).filter(Order.vendor_id == vp.id)
            .order_by(Order.created_at.desc()).all())
