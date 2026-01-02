# CloudOpsHub - Microservice-Based SaaS Platform

A comprehensive multi-tenant SaaS platform built with microservices architecture for team operations, project management, and system monitoring.

## 🏗️ Architecture Overview

CloudOpsHub consists of 7 independent microservices, each with its own database and deployment:

```
┌──────────────┐
│ API Gateway  │ (Port 8000 - Entry Point)
└──────┬───────┘
       │
   ┌───┴──────────────────────────────┐
   │                                   │
┌──▼────────┐  ┌──────────┐  ┌───────▼──────┐
│ Auth      │  │ Org      │  │ User          │
│ Service   │  │ Service  │  │ Service       │
└───────────┘  └──────────┘  └───────────────┘
   │
┌──▼────────┐  ┌──────────┐  ┌───────▼──────┐
│ Project   │  │ Event    │  │ Monitor      │
│ Service   │  │ Service  │  │ Service       │
└───────────┘  └──────────┘  └───────────────┘
```

## 📋 Prerequisites

Before running this project, ensure you have the following installed:

- **Docker** (version 20.10 or higher)
- **Docker Compose** (version 2.0 or higher)
- **Git** (for cloning the repository)

### Verify Installation

```bash
# Check Docker version
docker --version

# Check Docker Compose version
docker compose version
```

## 🚀 Quick Start Guide

### Step 1: Clone or Navigate to Project Directory

If you have the project files, navigate to the project root:

```bash
cd cloudopshub
```

### Step 2: Build and Start All Services

Build and start all microservices using Docker Compose:

```bash
docker compose up --build
```

This command will:
- Build Docker images for all 7 services
- Create a Docker network for service communication
- Start all containers
- Link services together

**Note:** The first build may take 5-10 minutes as it downloads base images and installs dependencies.

### Step 3: Verify Services are Running

Wait for all services to start (you'll see logs in the terminal). Once ready, verify the API Gateway:

```bash
# In a new terminal window
curl http://localhost:8000/
```

Or open in your browser: `http://localhost:8000/`

You should see:
```json
{
  "message": "CloudOpsHub API Gateway",
  "services": ["auth", "org", "user", "project", "event", "monitor"],
  "status": "operational"
}
```

### Step 4: Check Service Health

Check if all services are healthy:

```bash
curl http://localhost:8000/monitor/health/all
```

## 📡 API Endpoints

All requests go through the API Gateway at `http://localhost:8000`

### Authentication Service

```bash
# Register a new user
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"username": "john_doe", "password": "secure123", "email": "john@example.com"}'

# Login
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username": "john_doe", "password": "secure123"}'

# Validate token
curl -X POST "http://localhost:8000/auth/validate-token" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### Organization Service

```bash
# Create organization
curl -X POST "http://localhost:8000/org/org" \
  -H "Content-Type: application/json" \
  -d '{"name": "Acme Corp", "description": "Software Company", "created_by": "john_doe"}'

# Get organization
curl "http://localhost:8000/org/org/Acme Corp"

# Add member to organization
curl -X POST "http://localhost:8000/org/org/Acme Corp/add" \
  -H "Content-Type: application/json" \
  -d '{"username": "jane_smith", "role": "member"}'
```

### User Service

```bash
# Create user profile
curl -X POST "http://localhost:8000/user/user" \
  -H "Content-Type: application/json" \
  -d '{"username": "john_doe", "email": "john@example.com", "full_name": "John Doe", "role": "admin"}'

# Get user profile
curl "http://localhost:8000/user/user/john_doe"

# Update user profile
curl -X PUT "http://localhost:8000/user/user/john_doe" \
  -H "Content-Type: application/json" \
  -d '{"role": "admin", "status": "active"}'
```

### Project Service

```bash
# Create project
curl -X POST "http://localhost:8000/project/project" \
  -H "Content-Type: application/json" \
  -d '{"name": "WebApp", "org": "Acme Corp", "description": "Main web application", "created_by": "john_doe"}'

# Get project
curl "http://localhost:8000/project/project/WebApp"

# Assign member to project
curl -X POST "http://localhost:8000/project/project/WebApp/assign/jane_smith"

# List projects by organization
curl "http://localhost:8000/project/projects?org=Acme Corp"
```

### Event Service

```bash
# Log an event
curl -X POST "http://localhost:8000/event/event" \
  -H "Content-Type: application/json" \
  -d '{"source": "webapp", "message": "User logged in", "severity": "info", "org": "Acme Corp"}'

# List events
curl "http://localhost:8000/event/event"

# Get event statistics
curl "http://localhost:8000/event/event/stats"
```

### Monitor Service

```bash
# Check all services health
curl "http://localhost:8000/monitor/health/all"

# Check specific service
curl "http://localhost:8000/monitor/health/auth-service"

# Monitor service health
curl "http://localhost:8000/monitor/health"
```

## 🧪 Testing the Platform

### Complete Workflow Example

1. **Register and Login:**
```bash
# Register
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'

# Login (save the token)
TOKEN=$(curl -s -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}' | jq -r '.token')
```

2. **Create Organization:**
```bash
curl -X POST "http://localhost:8000/org/org" \
  -H "Content-Type: application/json" \
  -d '{"name": "MyCompany", "created_by": "admin"}'
```

3. **Create User Profile:**
```bash
curl -X POST "http://localhost:8000/user/user" \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "role": "admin", "status": "active"}'
```

4. **Create Project:**
```bash
curl -X POST "http://localhost:8000/project/project" \
  -H "Content-Type: application/json" \
  -d '{"name": "Project1", "org": "MyCompany", "created_by": "admin"}'
```

5. **Log Event:**
```bash
curl -X POST "http://localhost:8000/event/event" \
  -H "Content-Type: application/json" \
  -d '{"source": "api", "message": "Project created", "severity": "info"}'
```

## 🛠️ Development Commands

### Start Services in Background

```bash
docker compose up -d
```

### View Logs

```bash
# All services
docker compose logs -f

# Specific service
docker compose logs -f api-gateway
docker compose logs -f auth-service
```

### Stop Services

```bash
docker compose down
```

### Rebuild a Specific Service

```bash
docker compose build api-gateway
docker compose up -d api-gateway
```

### Access Service Directly (for debugging)

Services are accessible within the Docker network. To access directly:

```bash
# Execute command inside a container
docker exec -it cloudopshub-auth-service bash

# Check service logs
docker logs cloudopshub-auth-service
```

## 📁 Project Structure

```
cloudopshub/
├── api-gateway/
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── auth-service/
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── org-service/
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── user-service/
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── project-service/
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── event-service/
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── monitor-service/
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── docker-compose.yml
├── README.md
└── ACHIEVEMENTS.md
```

## 🔧 Troubleshooting

### Services Not Starting

1. **Check if ports are in use:**
```bash
# Windows
netstat -ano | findstr :8000

# Linux/Mac
lsof -i :8000
```

2. **Check Docker is running:**
```bash
docker ps
```

3. **View error logs:**
```bash
docker compose logs
```

### Connection Refused Errors

- Ensure all services are fully started (wait 30-60 seconds after `docker compose up`)
- Check service health: `curl http://localhost:8000/monitor/health/all`
- Verify Docker network: `docker network ls`

### Service Communication Issues

- Services communicate via service names (e.g., `auth-service:8000`)
- Ensure all services are on the same Docker network (`cloudopshub-network`)
- Check `docker-compose.yml` network configuration

## 🌐 Accessing Services

- **API Gateway:** http://localhost:8000
- **API Documentation (Swagger):** http://localhost:8000/docs (for each service, access via gateway)
- **Health Check:** http://localhost:8000/monitor/health/all

## 📝 Notes

- All services use in-memory storage (data is lost on restart)
- For production, replace in-memory storage with databases (PostgreSQL, MongoDB, etc.)
- JWT tokens expire after 24 hours
- Services are stateless and can be scaled independently

## 🚀 Next Steps

1. Add persistent databases (PostgreSQL/MongoDB) to each service
2. Implement authentication middleware in API Gateway
3. Add rate limiting and request validation
4. Set up centralized logging
5. Add service discovery and load balancing
6. Implement CI/CD pipelines
7. Add monitoring and alerting

## 📄 License

This project is for educational and demonstration purposes.

---

**Happy Coding! 🎉**

For questions or issues, check the logs or review the service-specific code in each directory.


