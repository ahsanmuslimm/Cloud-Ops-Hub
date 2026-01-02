from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
import requests
import os

app = FastAPI(title="CloudOpsHub API Gateway")

# Service discovery - using environment variables with defaults
SERVICE_MAP = {
    "auth": os.getenv("AUTH_SERVICE_URL", "http://auth-service:8000"),
    "org": os.getenv("ORG_SERVICE_URL", "http://org-service:8000"),
    "user": os.getenv("USER_SERVICE_URL", "http://user-service:8000"),
    "project": os.getenv("PROJECT_SERVICE_URL", "http://project-service:8000"),
    "event": os.getenv("EVENT_SERVICE_URL", "http://event-service:8000"),
    "monitor": os.getenv("MONITOR_SERVICE_URL", "http://monitor-service:8000"),
}

@app.get("/")
def root():
    return {
        "message": "CloudOpsHub API Gateway",
        "services": list(SERVICE_MAP.keys()),
        "status": "operational"
    }

@app.get("/health")
def health():
    return {"status": "UP", "service": "api-gateway"}

@app.api_route("/{service}/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy(service: str, path: str, request: Request):
    """
    Proxy requests to appropriate microservices
    """
    if service not in SERVICE_MAP:
        raise HTTPException(status_code=404, detail=f"Service '{service}' not found")
    
    target_url = f"{SERVICE_MAP[service]}/{path}"
    
    # Prepare headers (remove host to avoid conflicts)
    headers = dict(request.headers)
    headers.pop("host", None)
    headers.pop("content-length", None)
    
    # Get request body if present
    body = None
    if request.method in ["POST", "PUT", "PATCH"]:
        try:
            body = await request.json()
        except:
            body = await request.body()
    
    # Forward query parameters
    query_params = dict(request.query_params)
    
    try:
        response = requests.request(
            method=request.method,
            url=target_url,
            headers=headers,
            json=body if isinstance(body, dict) else None,
            data=body if not isinstance(body, dict) else None,
            params=query_params,
            timeout=30
        )
        
        # Return response with appropriate status code
        return JSONResponse(
            content=response.json() if response.headers.get("content-type", "").startswith("application/json") else {"data": response.text},
            status_code=response.status_code
        )
    except requests.exceptions.ConnectionError:
        raise HTTPException(
            status_code=503,
            detail=f"Service '{service}' is unavailable"
        )
    except requests.exceptions.Timeout:
        raise HTTPException(
            status_code=504,
            detail=f"Service '{service}' request timeout"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Gateway error: {str(e)}"
        )


