from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
import jwt
import datetime
import hashlib
from typing import Optional

app = FastAPI(title="Authentication Service")

SECRET_KEY = "cloudopshub-secret-key-change-in-production"
ALGORITHM = "HS256"
TOKEN_EXPIRY_HOURS = 24

security = HTTPBearer()

# In-memory storage (replace with database in production)
users_db = {}

class UserRegister(BaseModel):
    username: str
    password: str
    email: Optional[str] = None

class UserLogin(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    token: str
    user: str
    expires_at: str

def hash_password(password: str) -> str:
    """Simple password hashing (use bcrypt in production)"""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password: str, hashed: str) -> bool:
    return hash_password(password) == hashed

def create_token(username: str) -> str:
    """Create JWT token"""
    expiry = datetime.datetime.utcnow() + datetime.timedelta(hours=TOKEN_EXPIRY_HOURS)
    payload = {
        "user": username,
        "exp": expiry,
        "iat": datetime.datetime.utcnow()
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    """Verify and decode JWT token"""
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

@app.get("/")
def root():
    return {"service": "authentication-service", "status": "operational"}

@app.get("/health")
def health():
    return {"status": "UP", "service": "auth-service"}

@app.post("/register", response_model=dict)
def register(user_data: UserRegister):
    """Register a new user"""
    if user_data.username in users_db:
        raise HTTPException(status_code=400, detail="Username already exists")
    
    users_db[user_data.username] = {
        "username": user_data.username,
        "password_hash": hash_password(user_data.password),
        "email": user_data.email,
        "created_at": datetime.datetime.utcnow().isoformat()
    }
    
    return {
        "status": "registered",
        "username": user_data.username,
        "message": "User registered successfully"
    }

@app.post("/login", response_model=TokenResponse)
def login(user_data: UserLogin):
    """Authenticate user and return JWT token"""
    if user_data.username not in users_db:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    stored_user = users_db[user_data.username]
    if not verify_password(user_data.password, stored_user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = create_token(user_data.username)
    expiry = datetime.datetime.utcnow() + datetime.timedelta(hours=TOKEN_EXPIRY_HOURS)
    
    return TokenResponse(
        token=token,
        user=user_data.username,
        expires_at=expiry.isoformat()
    )

@app.post("/validate-token")
def validate_token(token_data: dict = Depends(verify_token)):
    """Validate JWT token"""
    return {
        "valid": True,
        "user": token_data.get("user"),
        "expires_at": datetime.datetime.fromtimestamp(token_data.get("exp")).isoformat()
    }

@app.get("/users")
def list_users():
    """List all users (admin endpoint)"""
    return {
        "users": [
            {"username": username, "email": data.get("email"), "created_at": data.get("created_at")}
            for username, data in users_db.items()
        ]
    }


