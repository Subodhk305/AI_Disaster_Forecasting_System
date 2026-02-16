"""
Authentication Routes
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta
from app.dependencies import get_db
from app.auth import verify_password, create_access_token, get_current_user
from app.schemas.user_schema import Token, UserCreate, UserResponse
from app.config import settings

router = APIRouter()

@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """Authenticate user and return JWT token"""
    # Query user
    result = db.execute(
        "SELECT id, username, email, password_hash, role, is_active FROM users WHERE username = %s",
        (form_data.username,)
    )
    user = result.fetchone()
    
    if not user or not verify_password(form_data.password, user['password_hash']):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user['is_active']:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive"
        )
    
    # Update last login
    db.execute(
        "UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = %s",
        (user['id'],)
    )
    db.commit()
    
    # Create access token
    access_token_expires = timedelta(minutes=settings.JWT_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user['username'], "role": user['role']},
        expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": user['role'],
        "username": user['username']
    }

@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user = Depends(get_current_user)):
    """Get current user information"""
    return current_user

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user: UserCreate, db: Session = Depends(get_db)):
    """Register new user (admin only in production)"""
    from app.auth import get_password_hash
    
    # Check if username exists
    existing = db.execute(
        "SELECT id FROM users WHERE username = %s OR email = %s",
        (user.username, user.email)
    ).fetchone()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username or email already registered"
        )
    
    # Create user
    hashed_password = get_password_hash(user.password)
    result = db.execute(
        """INSERT INTO users (username, email, password_hash, role, full_name, organization)
           VALUES (%s, %s, %s, %s, %s, %s) RETURNING *""",
        (user.username, user.email, hashed_password, user.role, user.full_name, user.organization)
    )
    db.commit()
    new_user = result.fetchone()
    
    return new_user
