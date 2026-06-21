"""Authentication & registration routes."""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import Role, User, VendorProfile
from app.schemas import LoginInput, Token, UserCreate, UserOut
from app.security import create_access_token, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])


def _issue(user: User) -> Token:
    return Token(access_token=create_access_token(str(user.id)), user=UserOut.model_validate(user))


@router.post("/register", response_model=Token, status_code=201)
def register(payload: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == payload.email).first():
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already registered")
    if payload.role == Role.vendor and not payload.business_name:
        raise HTTPException(422, "business_name is required for vendor accounts")

    user = User(name=payload.name, email=payload.email,
                hashed_password=hash_password(payload.password), role=payload.role)
    db.add(user); db.flush()

    if payload.role == Role.vendor:
        db.add(VendorProfile(user_id=user.id, business_name=payload.business_name))
    db.commit(); db.refresh(user)
    return _issue(user)


@router.post("/login", response_model=Token)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    # OAuth2 form uses `username` for the email field.
    user = db.query(User).filter(User.email == form.username).first()
    if not user or not verify_password(form.password, user.hashed_password):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Incorrect email or password")
    return _issue(user)


@router.post("/login-json", response_model=Token)
def login_json(payload: LoginInput, db: Session = Depends(get_db)):
    """JSON login (used by the React frontend)."""
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Incorrect email or password")
    return _issue(user)


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user
