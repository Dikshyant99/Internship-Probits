from typing import Any
from fastapi import FastAPI, HTTPException

app= FastAPI(title="First API")

jobs:dict[int,dict[str,Any]]={
    1 : {"id":1,"title":"BackendEngineer","status":"open"},
    2 : {"id":2,"title":"frontendEngineer","status":"open"}
}

@app.get("/jobs")

def list_jobs()->list[dict[str, Any]]:
    return list (jobs.values())

@app.get("/jobs/{job_id}")

def list_job_by_id(job_id:int)->dict[str,Any]:
    if job_id not in jobs:
        raise HTTPException (status_code=404,detail=f"job{job_id}not found")
    return jobs[job_id]    

    