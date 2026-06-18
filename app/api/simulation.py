from fastapi import APIRouter, BackgroundTasks
from app.schemas.responses import SimulationRequest
from app.services.simulation import simulate_traffic_bg

router = APIRouter()

@router.post("/attack", summary="Simulate Attack", description="Triggers a simulated adversarial burst attack in the background.")
async def simulate_attack(request: SimulationRequest, background_tasks: BackgroundTasks):
    background_tasks.add_task(simulate_traffic_bg, request.count, True)
    return {"message": f"Simulation of {request.count} attacks started in background."}

@router.post("/traffic", summary="Simulate Normal Traffic", description="Triggers simulated normal inference requests in the background.")
async def simulate_traffic(request: SimulationRequest, background_tasks: BackgroundTasks):
    background_tasks.add_task(simulate_traffic_bg, request.count, False)
    return {"message": f"Simulation of {request.count} normal requests started in background."}
