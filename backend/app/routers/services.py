"""Service catalogue: public discovery (search + filters) and vendor-owned CRUD."""
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import require_roles
from app.models import Category, Role, Service, User, VendorProfile
from app.schemas import CategoryOut, ServiceCreate, ServiceOut, ServiceUpdate

router = APIRouter(tags=["services"])


@router.get("/categories", response_model=list[CategoryOut])
def list_categories(db: Session = Depends(get_db)):
    return db.query(Category).order_by(Category.name).all()


@router.get("/services", response_model=list[ServiceOut])
def list_services(
    db: Session = Depends(get_db),
    q: Optional[str] = Query(None, description="Search in title/description"),
    category: Optional[str] = Query(None, description="Category slug"),
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    vendor_id: Optional[int] = None,
):
    """Public, searchable marketplace catalogue."""
    query = db.query(Service).filter(Service.is_active.is_(True))
    if q:
        like = f"%{q}%"
        query = query.filter(or_(Service.title.ilike(like), Service.description.ilike(like)))
    if category:
        query = query.join(Category).filter(Category.slug == category)
    if min_price is not None:
        query = query.filter(Service.price >= min_price)
    if max_price is not None:
        query = query.filter(Service.price <= max_price)
    if vendor_id is not None:
        query = query.filter(Service.vendor_id == vendor_id)
    return query.order_by(Service.created_at.desc()).all()


@router.get("/services/{service_id}", response_model=ServiceOut)
def get_service(service_id: int, db: Session = Depends(get_db)):
    svc = db.get(Service, service_id)
    if not svc:
        raise HTTPException(404, "Service not found")
    return svc


def _vendor_profile(user: User, db: Session) -> VendorProfile:
    vp = db.query(VendorProfile).filter(VendorProfile.user_id == user.id).first()
    if not vp:
        raise HTTPException(400, "Vendor profile missing")
    return vp


@router.post("/services", response_model=ServiceOut, status_code=201)
def create_service(payload: ServiceCreate, db: Session = Depends(get_db),
                   user: User = Depends(require_roles(Role.vendor))):
    if not db.get(Category, payload.category_id):
        raise HTTPException(422, "Invalid category_id")
    vp = _vendor_profile(user, db)
    svc = Service(vendor_id=vp.id, **payload.model_dump())
    db.add(svc); db.commit(); db.refresh(svc)
    return svc


@router.put("/services/{service_id}", response_model=ServiceOut)
def update_service(service_id: int, payload: ServiceUpdate, db: Session = Depends(get_db),
                   user: User = Depends(require_roles(Role.vendor))):
    svc = db.get(Service, service_id)
    if not svc:
        raise HTTPException(404, "Service not found")
    vp = _vendor_profile(user, db)
    if svc.vendor_id != vp.id:                       # ownership check
        raise HTTPException(403, "You can only edit your own services")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(svc, k, v)
    db.commit(); db.refresh(svc)
    return svc


@router.delete("/services/{service_id}", status_code=204)
def delete_service(service_id: int, db: Session = Depends(get_db),
                   user: User = Depends(require_roles(Role.vendor))):
    svc = db.get(Service, service_id)
    if not svc:
        raise HTTPException(404, "Service not found")
    vp = _vendor_profile(user, db)
    if svc.vendor_id != vp.id:
        raise HTTPException(403, "You can only delete your own services")
    db.delete(svc); db.commit()
