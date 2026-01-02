from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List
import datetime

app = FastAPI(title="Event Service")

# In-memory storage (replace with database in production)
events_db = []

class EventCreate(BaseModel):
    source: str  # service name or identifier
    message: str
    severity: str = "info"  # info, warning, error, critical
    metadata: Optional[dict] = None
    org: Optional[str] = None
    project: Optional[str] = None

class EventResponse(BaseModel):
    id: int
    source: str
    message: str
    severity: str
    metadata: Optional[dict]
    org: Optional[str]
    project: Optional[str]
    timestamp: str

@app.get("/")
def root():
    return {"service": "event-service", "status": "operational"}

@app.get("/health")
def health():
    return {"status": "UP", "service": "event-service"}

@app.post("/event", response_model=EventResponse)
def log_event(event_data: EventCreate):
    """Log a new event"""
    event_id = len(events_db) + 1
    timestamp = datetime.datetime.utcnow().isoformat()
    
    event = {
        "id": event_id,
        "source": event_data.source,
        "message": event_data.message,
        "severity": event_data.severity,
        "metadata": event_data.metadata or {},
        "org": event_data.org,
        "project": event_data.project,
        "timestamp": timestamp
    }
    
    events_db.append(event)
    
    return EventResponse(**event)

@app.get("/event", response_model=List[EventResponse])
def list_events(
    source: Optional[str] = None,
    severity: Optional[str] = None,
    org: Optional[str] = None,
    project: Optional[str] = None,
    limit: int = 100
):
    """List events with optional filtering"""
    filtered_events = events_db.copy()
    
    # Apply filters
    if source:
        filtered_events = [e for e in filtered_events if e["source"] == source]
    if severity:
        filtered_events = [e for e in filtered_events if e["severity"] == severity]
    if org:
        filtered_events = [e for e in filtered_events if e.get("org") == org]
    if project:
        filtered_events = [e for e in filtered_events if e.get("project") == project]
    
    # Sort by timestamp (newest first) and limit
    filtered_events.sort(key=lambda x: x["timestamp"], reverse=True)
    filtered_events = filtered_events[:limit]
    
    return [EventResponse(**event) for event in filtered_events]

@app.get("/event/{event_id}", response_model=EventResponse)
def get_event(event_id: int):
    """Get a specific event by ID"""
    if event_id < 1 or event_id > len(events_db):
        raise HTTPException(status_code=404, detail="Event not found")
    
    event = events_db[event_id - 1]
    return EventResponse(**event)

@app.get("/event/stats")
def get_event_stats():
    """Get event statistics"""
    total_events = len(events_db)
    
    severity_counts = {}
    source_counts = {}
    
    for event in events_db:
        # Count by severity
        severity = event["severity"]
        severity_counts[severity] = severity_counts.get(severity, 0) + 1
        
        # Count by source
        source = event["source"]
        source_counts[source] = source_counts.get(source, 0) + 1
    
    return {
        "total_events": total_events,
        "severity_distribution": severity_counts,
        "source_distribution": source_counts,
        "latest_event": events_db[-1]["timestamp"] if events_db else None
    }

@app.delete("/event/clear")
def clear_events():
    """Clear all events (admin endpoint)"""
    count = len(events_db)
    events_db.clear()
    return {
        "message": f"Cleared {count} events",
        "remaining": 0
    }


