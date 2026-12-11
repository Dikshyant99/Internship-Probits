from typing import Any
from fastapi.testclient import TestClient

NEW_JOB={
    "title": "Backend Engineer",
    "description": "Build APIs",
    "location": "Kathmandu",
    
}

def create_job(*, client:TestClient, title:str)->dict[str,Any]:
    """Helper: create a job through the API and return its JSON."""
    response=client.post("/jobs",json={**NEW_JOB,"title":title})
    assert response.status_code==201
    data:dict[str,Any]=response.json()
    return data