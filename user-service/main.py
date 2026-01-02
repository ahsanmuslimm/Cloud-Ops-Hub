from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import datetime

app = FastAPI(title="User Service")

# In-memory storage (replace with database in production)
user_profiles_db = {}

class UserProfileCreate(BaseModel):
    username: str
    email: Optional[str] = None
    full_name: Optional[str] = None
    role: str = "member"  # admin, member, viewer
    status: str = "active"  # active, inactive, suspended

class UserProfileUpdate(BaseModel):
    email: Optional[str] = None
    full_name: Optional[str] = None
    role: Optional[str] = None
    status: Optional[str] = None

class UserProfileResponse(BaseModel):
    username: str
    email: Optional[str]
    full_name: Optional[str]
    role: str
    status: str
    created_at: str
    updated_at: str

@app.get("/")
def root():
    return {"service": "user-service", "status": "operational"}

@app.get("/health")
def health():
    return {"status": "UP", "service": "user-service"}

@app.post("/user", response_model=UserProfileResponse)
def create_user_profile(profile_data: UserProfileCreate):
    """Create a new user profile"""
    if profile_data.username in user_profiles_db:
        raise HTTPException(status_code=400, detail="User profile already exists")
    
    now = datetime.datetime.utcnow().isoformat()
    user_profiles_db[profile_data.username] = {
        "username": profile_data.username,
        "email": profile_data.email,
        "full_name": profile_data.full_name,
        "role": profile_data.role,
        "status": profile_data.status,
        "created_at": now,
        "updated_at": now
    }
    
    return UserProfileResponse(**user_profiles_db[profile_data.username])

@app.get("/user/{username}", response_model=UserProfileResponse)
def get_user_profile(username: str):
    """Get user profile by username"""
    if username not in user_profiles_db:
        raise HTTPException(status_code=404, detail="User profile not found")
    
    return UserProfileResponse(**user_profiles_db[username])

@app.put("/user/{username}", response_model=UserProfileResponse)
def update_user_profile(username: str, profile_update: UserProfileUpdate):
    """Update user profile"""
    if username not in user_profiles_db:
        raise HTTPException(status_code=404, detail="User profile not found")
    
    profile = user_profiles_db[username]
    
    # Update only provided fields
    if profile_update.email is not None:
        profile["email"] = profile_update.email
    if profile_update.full_name is not None:
        profile["full_name"] = profile_update.full_name
    if profile_update.role is not None:
        profile["role"] = profile_update.role
    if profile_update.status is not None:
        profile["status"] = profile_update.status
    
    profile["updated_at"] = datetime.datetime.utcnow().isoformat()
    
    return UserProfileResponse(**profile)

@app.delete("/user/{username}")
def delete_user_profile(username: str):
    """Delete user profile"""
    if username not in user_profiles_db:
        raise HTTPException(status_code=404, detail="User profile not found")
    
    del user_profiles_db[username]
    
    return {
        "message": f"User profile '{username}' deleted successfully",
        "username": username
    }

@app.get("/users")
def list_users(role: Optional[str] = None, status: Optional[str] = None):
    """List all user profiles with optional filtering"""
    users = list(user_profiles_db.values())
    
    # Apply filters
    if role:
        users = [u for u in users if u["role"] == role]
    if status:
        users = [u for u in users if u["status"] == status]
    
    return {
        "users": users,
        "count": len(users),
        "filters": {"role": role, "status": status}
    }

@app.get("/user/{username}/role")
def get_user_role(username: str):
    """Get user role"""
    if username not in user_profiles_db:
        raise HTTPException(status_code=404, detail="User profile not found")
    
    return {
        "username": username,
        "role": user_profiles_db[username]["role"]
    }


