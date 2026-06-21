"""
Database models — the entity-relationship core of the marketplace.

Relationships (ERD):
  User (1) ──── (0..1) VendorProfile           # a vendor user has one profile
  VendorProfile (1) ──── (*) Service           # a vendor offers many services
  Category (1) ──── (*) Service                # services grouped by category
  User (1) ──── (*) Order                       # an end-user places many orders
  Service (1) ──── (*) Order                    # a service is booked many times
  VendorProfile (1) ──── (*) Order              # orders routed to the vendor
  Order (1) ──── (0..1) Transaction             # each paid order has one txn
"""
import enum
from datetime import datetime

from sqlalchemy import (Boolean, Column, DateTime, Enum, Float, ForeignKey,
                        Integer, String, Text)
from sqlalchemy.orm import relationship

from app.database import Base


class Role(str, enum.Enum):
    admin = "admin"
    vendor = "vendor"
    user = "user"


class OrderStatus(str, enum.Enum):
    pending = "pending"
    paid = "paid"
    completed = "completed"
    cancelled = "cancelled"


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(Enum(Role), default=Role.user, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    vendor_profile = relationship("VendorProfile", back_populates="user", uselist=False)
    orders = relationship("Order", back_populates="user")


class VendorProfile(Base):
    __tablename__ = "vendor_profiles"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    business_name = Column(String(160), nullable=False)
    description = Column(Text, default="")
    phone = Column(String(40), default="")

    user = relationship("User", back_populates="vendor_profile")
    services = relationship("Service", back_populates="vendor")
    orders = relationship("Order", back_populates="vendor")


class Category(Base):
    __tablename__ = "categories"
    id = Column(Integer, primary_key=True)
    name = Column(String(80), unique=True, nullable=False)
    slug = Column(String(80), unique=True, index=True, nullable=False)

    services = relationship("Service", back_populates="category")


class Service(Base):
    __tablename__ = "services"
    id = Column(Integer, primary_key=True)
    vendor_id = Column(Integer, ForeignKey("vendor_profiles.id"), nullable=False)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)
    title = Column(String(160), nullable=False, index=True)
    description = Column(Text, default="")
    price = Column(Float, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    vendor = relationship("VendorProfile", back_populates="services")
    category = relationship("Category", back_populates="services")
    orders = relationship("Order", back_populates="service")


class Order(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    service_id = Column(Integer, ForeignKey("services.id"), nullable=False)
    vendor_id = Column(Integer, ForeignKey("vendor_profiles.id"), nullable=False)
    amount = Column(Float, nullable=False)
    status = Column(Enum(OrderStatus), default=OrderStatus.pending, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="orders")
    service = relationship("Service", back_populates="orders")
    vendor = relationship("VendorProfile", back_populates="orders")
    transaction = relationship("Transaction", back_populates="order", uselist=False)


class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey("orders.id"), unique=True, nullable=False)
    provider = Column(String(40), default="sandbox")
    reference = Column(String(80), nullable=False)
    status = Column(String(20), nullable=False)  # success / failed
    amount = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    order = relationship("Order", back_populates="transaction")
