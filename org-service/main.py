from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import datetime

app = FastAPI(title="Organization Service")

# In-memory storage (replace with database in production)
orgs_db = {}
org_members_db = {}  # org_name -> [list of usernames]

class OrganizationCreate(BaseModel):
    name: str
    description: Optional[str] = None
    created_by: str

class MemberAdd(BaseModel):
    username: str
    role: Optional[str] = "member"  # admin, member, viewer

class OrganizationResponse(BaseModel):
    name: str
    description: Optional[str]
    created_by: str
    created_at: str
    member_count: int

@app.get("/")
def root():
    return {"service": "organization-service", "status": "operational"}

@app.get("/health")
def health():
    return {"status": "UP", "service": "org-service"}

@app.post("/org", response_model=OrganizationResponse)
def create_organization(org_data: OrganizationCreate):
    """Create a new organization (tenant)"""
    if org_data.name in orgs_db:
        raise HTTPException(status_code=400, detail="Organization already exists")
    
    orgs_db[org_data.name] = {
        "name": org_data.name,
        "description": org_data.description,
        "created_by": org_data.created_by,
        "created_at": datetime.datetime.utcnow().isoformat()
    }
    
    # Initialize members list
    org_members_db[org_data.name] = [org_data.created_by]
    
    return OrganizationResponse(
        name=org_data.name,
        description=org_data.description,
        created_by=org_data.created_by,
        created_at=orgs_db[org_data.name]["created_at"],
        member_count=1
    )

@app.get("/org/{org_name}", response_model=OrganizationResponse)
def get_organization(org_name: str):
    """Get organization details"""
    if org_name not in orgs_db:
        raise HTTPException(status_code=404, detail="Organization not found")
    
    org = orgs_db[org_name]
    members = org_members_db.get(org_name, [])
    
    return OrganizationResponse(
        name=org["name"],
        description=org.get("description"),
        created_by=org["created_by"],
        created_at=org["created_at"],
        member_count=len(members)
    )

@app.post("/org/{org_name}/add")
def add_member(org_name: str, member_data: MemberAdd):
    """Add a member to an organization"""
    if org_name not in orgs_db:
        raise HTTPException(status_code=404, detail="Organization not found")
    
    if org_name not in org_members_db:
        org_members_db[org_name] = []
    
    if member_data.username in org_members_db[org_name]:
        raise HTTPException(status_code=400, detail="User already a member")
    
    org_members_db[org_name].append(member_data.username)
    
    return {
        "org": org_name,
        "username": member_data.username,
        "role": member_data.role,
        "members": org_members_db[org_name],
        "message": "Member added successfully"
    }

@app.get("/org/{org_name}/members")
def list_members(org_name: str):
    """List all members of an organization"""
    if org_name not in orgs_db:
        raise HTTPException(status_code=404, detail="Organization not found")
    
    members = org_members_db.get(org_name, [])
    
    return {
        "org": org_name,
        "members": members,
        "count": len(members)
    }

@app.delete("/org/{org_name}/remove/{username}")
def remove_member(org_name: str, username: str):
    """Remove a member from an organization"""
    if org_name not in orgs_db:
        raise HTTPException(status_code=404, detail="Organization not found")
    
    if org_name not in org_members_db:
        raise HTTPException(status_code=404, detail="No members found")
    
    if username not in org_members_db[org_name]:
        raise HTTPException(status_code=404, detail="User not a member")
    
    org_members_db[org_name].remove(username)
    
    return {
        "org": org_name,
        "username": username,
        "message": "Member removed successfully",
        "remaining_members": org_members_db[org_name]
    }

@app.get("/orgs")
def list_organizations():
    """List all organizations"""
    orgs_list = []
    for org_name, org_data in orgs_db.items():
        members = org_members_db.get(org_name, [])
        orgs_list.append({
            "name": org_name,
            "description": org_data.get("description"),
            "created_by": org_data.get("created_by"),
            "created_at": org_data.get("created_at"),
            "member_count": len(members)
        })
    
    return {"organizations": orgs_list, "count": len(orgs_list)}


