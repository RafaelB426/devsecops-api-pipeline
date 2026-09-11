from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(
    title="Cloud DevSecOps Microservice",
    version="1.0.0"
)

class SystemPayload(BaseModel):
  service_name: str = Field(..., min_length=2, max_length=50)
  environment: str = Field(..., pattern="^(development|staging|production)$")

@app.get("/health", status_code=200)
def health_check():
    return {"status": "healthy", "uptime": "operational"}

@app.post("/api/v1/telemetry", status_code=201)
def process_telemetry(payload: SystemPayload):
    if not payload.service_name.strip():
        raise HTTPException(status_code=400, detail="service_name cannot be blank")
    return {
        "message": "Telemetry recorded",
        "service": payload.service_name,
        "env": payload.environment
    }