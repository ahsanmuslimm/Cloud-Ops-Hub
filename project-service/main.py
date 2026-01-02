from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List
import datetime

app = FastAPI(title="Project Service")

# In-memory storage (replace with database in production)
projects_db = {}
project_members_db = {}  # project_name -> [list of usernames]

class ProjectCreate(BaseModel):
    name: str
    org: str
    description: Optional[str] = None
    created_by: str
    status: str = "active"  # active, inactive, archived

class ProjectUpdate(BaseModel):
    description: Optional[str] = None
    status: Optional[str] = None

class ProjectResponse(BaseModel):
    name: str
    org: str
    description: Optional[str]
    status: str
    created_by: str
    created_at: str
    updated_at: str
    member_count: int

@app.get("/")
def root():
    return {"service": "project-service", "status": "operational"}

@app.get("/health")
def health():
    return {"status": "UP", "service": "project-service"}

@app.post("/project", response_model=ProjectResponse)
def create_project(project_data: ProjectCreate):
    """Create a new project/service"""
    if project_data.name in projects_db:
        raise HTTPException(status_code=400, detail="Project already exists")
    
    now = datetime.datetime.utcnow().isoformat()
    projects_db[project_data.name] = {
        "name": project_data.name,
        "org": project_data.org,
        "description": project_data.description,
        "status": project_data.status,
        "created_by": project_data.created_by,
        "created_at": now,
        "updated_at": now
    }
    
    # Initialize members list
    project_members_db[project_data.name] = [project_data.created_by]
    
    return ProjectResponse(
        name=project_data.name,
        org=project_data.org,
        description=project_data.description,
        status=project_data.status,
        created_by=project_data.created_by,
        created_at=now,
        updated_at=now,
        member_count=1
    )

@app.get("/project/{project_name}", response_model=ProjectResponse)
def get_project(project_name: str):
    """Get project details"""
    if project_name not in projects_db:
        raise HTTPException(status_code=404, detail="Project not found")
    
    project = projects_db[project_name]
    members = project_members_db.get(project_name, [])
    
    return ProjectResponse(
        name=project["name"],
        org=project["org"],
        description=project.get("description"),
        status=project["status"],
        created_by=project["created_by"],
        created_at=project["created_at"],
        updated_at=project["updated_at"],
        member_count=len(members)
    )

@app.put("/project/{project_name}", response_model=ProjectResponse)
def update_project(project_name: str, project_update: ProjectUpdate):
    """Update project details"""
    if project_name not in projects_db:
        raise HTTPException(status_code=404, detail="Project not found")
    
    project = projects_db[project_name]
    
    if project_update.description is not None:
        project["description"] = project_update.description
    if project_update.status is not None:
        project["status"] = project_update.status
    
    project["updated_at"] = datetime.datetime.utcnow().isoformat()
    
    members = project_members_db.get(project_name, [])
    
    return ProjectResponse(
        name=project["name"],
        org=project["org"],
        description=project.get("description"),
        status=project["status"],
        created_by=project["created_by"],
        created_at=project["created_at"],
        updated_at=project["updated_at"],
        member_count=len(members)
    )

@app.post("/project/{project_name}/assign/{username}")
def assign_member(project_name: str, username: str):
    """Assign a member to a project"""
    if project_name not in projects_db:
        raise HTTPException(status_code=404, detail="Project not found")
    
    if project_name not in project_members_db:
        project_members_db[project_name] = []
    
    if username in project_members_db[project_name]:
        raise HTTPException(status_code=400, detail="User already assigned to project")
    
    project_members_db[project_name].append(username)
    
    return {
        "project": project_name,
        "username": username,
        "members": project_members_db[project_name],
        "message": "Member assigned successfully"
    }

@app.get("/project/{project_name}/members")
def list_project_members(project_name: str):
    """List all members assigned to a project"""
    if project_name not in projects_db:
        raise HTTPException(status_code=404, detail="Project not found")
    
    members = project_members_db.get(project_name, [])
    
    return {
        "project": project_name,
        "members": members,
        "count": len(members)
    }

@app.get("/projects")
def list_projects(org: Optional[str] = None, status: Optional[str] = None):
    """List all projects with optional filtering"""
    projects_list = []
    
    for project_name, project_data in projects_db.items():
        # Apply filters
        if org and project_data["org"] != org:
            continue
        if status and project_data["status"] != status:
            continue
        
        members = project_members_db.get(project_name, [])
        projects_list.append({
            "name": project_name,
            "org": project_data["org"],
            "description": project_data.get("description"),
            "status": project_data["status"],
            "created_by": project_data["created_by"],
            "created_at": project_data["created_at"],
            "updated_at": project_data["updated_at"],
            "member_count": len(members)
        })
    
    return {
        "projects": projects_list,
        "count": len(projects_list),
        "filters": {"org": org, "status": status}
    }

@app.delete("/project/{project_name}")
def delete_project(project_name: str):
    """Delete a project"""
    if project_name not in projects_db:
        raise HTTPException(status_code=404, detail="Project not found")
    
    del projects_db[project_name]
    if project_name in project_members_db:
        del project_members_db[project_name]
    
    return {
        "message": f"Project '{project_name}' deleted successfully",
        "project": project_name
    }


