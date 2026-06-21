"""Pydantic schemas (API contracts)."""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field

from app.models import OrderStatus, Role


# ---- Auth / Users ----
class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str = Field(min_length=6)
    role: Role = Role.user
    business_name: Optional[str] = None   # required when role == vendor


class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: Role
    class Config: from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class LoginInput(BaseModel):
    email: EmailStr
    password: str


# ---- Categories ----
class CategoryOut(BaseModel):
    id: int
    name: str
    slug: str
    class Config: from_attributes = True


# ---- Services ----
class ServiceCreate(BaseModel):
    title: str
    description: str = ""
    price: float = Field(gt=0)
    category_id: int


class ServiceUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = Field(default=None, gt=0)
    category_id: Optional[int] = None
    is_active: Optional[bool] = None


class VendorMini(BaseModel):
    id: int
    business_name: str
    class Config: from_attributes = True


class ServiceOut(BaseModel):
    id: int
    title: str
    description: str
    price: float
    is_active: bool
    category: CategoryOut
    vendor: VendorMini
    created_at: datetime
    class Config: from_attributes = True


# ---- Vendor profile ----
class VendorOut(BaseModel):
    id: int
    business_name: str
    description: str
    phone: str
    class Config: from_attributes = True


# ---- Orders / Checkout ----
class CheckoutInput(BaseModel):
    service_id: int
    card_number: str = Field(min_length=4, description="Mock sandbox card number")
    card_name: str = "Test User"


class TransactionOut(BaseModel):
    id: int
    provider: str
    reference: str
    status: str
    amount: float
    class Config: from_attributes = True


class OrderOut(BaseModel):
    id: int
    amount: float
    status: OrderStatus
    created_at: datetime
    service: ServiceOut
    transaction: Optional[TransactionOut] = None
    class Config: from_attributes = True
