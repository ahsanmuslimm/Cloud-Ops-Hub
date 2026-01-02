from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, List, Optional
import requests
import datetime

app = FastAPI(title="Monitoring Service")

# Service URLs for health checks
SERVICE_URLS = {
    "api-gateway": "http://api-gateway:8000",
    "auth-service": "http://auth-service:8000",
    "org-service": "http://org-service:8000",
    "user-service": "http://user-service:8000",
    "project-service": "http://project-service:8000",
    "event-service": "http://event-service:8000",
    "monitor-service": "http://monitor-service:8000",
}

class ServiceHealth(BaseModel):
    service: str
    status: str  # UP, DOWN, DEGRADED
    response_time_ms: Optional[float] = None
    last_checked: str
    error: Optional[str] = None

class SystemHealth(BaseModel):
    overall_status: str
    services: List[ServiceHealth]
    timestamp: str
    healthy_count: int
    total_count: int

@app.get("/")
def root():
    return {"service": "monitoring-service", "status": "operational"}

@app.get("/health")
def health():
    """Health check for monitoring service itself"""
    return {
        "status": "UP",
        "service": "monitor-service",
        "timestamp": datetime.datetime.utcnow().isoformat()
    }

async def check_service_health(service_name: str, url: str) -> ServiceHealth:
    """Check health of a single service"""
    start_time = datetime.datetime.utcnow()
    timestamp = start_time.isoformat()
    
    try:
        response = requests.get(f"{url}/health", timeout=5)
        end_time = datetime.datetime.utcnow()
        response_time = (end_time - start_time).total_seconds() * 1000  # Convert to ms
        
        if response.status_code == 200:
            return ServiceHealth(
                service=service_name,
                status="UP",
                response_time_ms=round(response_time, 2),
                last_checked=timestamp,
                error=None
            )
        else:
            return ServiceHealth(
                service=service_name,
                status="DEGRADED",
                response_time_ms=round(response_time, 2),
                last_checked=timestamp,
                error=f"HTTP {response.status_code}"
            )
    except requests.exceptions.Timeout:
        return ServiceHealth(
            service=service_name,
            status="DOWN",
            response_time_ms=None,
            last_checked=timestamp,
            error="Request timeout"
        )
    except requests.exceptions.ConnectionError:
        return ServiceHealth(
            service=service_name,
            status="DOWN",
            response_time_ms=None,
            last_checked=timestamp,
            error="Connection refused"
        )
    except Exception as e:
        return ServiceHealth(
            service=service_name,
            status="DOWN",
            response_time_ms=None,
            last_checked=timestamp,
            error=str(e)
        )

@app.get("/health/all", response_model=SystemHealth)
async def check_all_services():
    """Check health of all services"""
    service_healths = []
    
    for service_name, url in SERVICE_URLS.items():
        health = await check_service_health(service_name, url)
        service_healths.append(health)
    
    # Calculate overall status
    healthy_count = sum(1 for s in service_healths if s.status == "UP")
    total_count = len(service_healths)
    
    if healthy_count == total_count:
        overall_status = "HEALTHY"
    elif healthy_count > total_count / 2:
        overall_status = "DEGRADED"
    else:
        overall_status = "UNHEALTHY"
    
    return SystemHealth(
        overall_status=overall_status,
        services=service_healths,
        timestamp=datetime.datetime.utcnow().isoformat(),
        healthy_count=healthy_count,
        total_count=total_count
    )

@app.get("/health/{service_name}", response_model=ServiceHealth)
async def check_service(service_name: str):
    """Check health of a specific service"""
    if service_name not in SERVICE_URLS:
        raise HTTPException(status_code=404, detail=f"Service '{service_name}' not found")
    
    url = SERVICE_URLS[service_name]
    return await check_service_health(service_name, url)

@app.get("/uptime")
def get_uptime_stats():
    """Get uptime statistics (simplified - in production, track over time)"""
    return {
        "message": "Uptime tracking requires persistent storage",
        "current_status": "All services operational",
        "timestamp": datetime.datetime.utcnow().isoformat()
    }


