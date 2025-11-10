"""Admin panel router: Docker container management."""

from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from typing import List
import asyncio

from backend.routers.auth import require_admin
from backend.services.docker_manager import DockerManager, get_docker_manager


router = APIRouter(prefix="/api/admin", tags=["admin"])


# ========================================
# DOCKER SERVICES MANAGEMENT
# ========================================

@router.get("/services")
async def list_services(
    admin_user: dict = Depends(require_admin),
    docker: DockerManager = Depends(get_docker_manager)
):
    """
    List all Docker containers/services.
    
    Requires admin role.
    """
    services = await docker.list_services()
    return {"services": services}


@router.get("/services/{name}")
async def get_service(
    name: str,
    admin_user: dict = Depends(require_admin),
    docker: DockerManager = Depends(get_docker_manager)
):
    """Get single service info."""
    service = await docker.get_service(name)
    if not service:
        raise HTTPException(status_code=404, detail=f"Service {name} not found")
    return service


@router.post("/services/{name}/start")
async def start_service(
    name: str,
    admin_user: dict = Depends(require_admin),
    docker: DockerManager = Depends(get_docker_manager)
):
    """Start a Docker container."""
    try:
        result = await docker.start_service(name)
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/services/{name}/stop")
async def stop_service(
    name: str,
    admin_user: dict = Depends(require_admin),
    docker: DockerManager = Depends(get_docker_manager)
):
    """Stop a Docker container."""
    try:
        result = await docker.stop_service(name)
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/services/{name}/restart")
async def restart_service(
    name: str,
    admin_user: dict = Depends(require_admin),
    docker: DockerManager = Depends(get_docker_manager)
):
    """Restart a Docker container."""
    try:
        result = await docker.restart_service(name)
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/services/{name}/logs")
async def get_service_logs(
    name: str,
    lines: int = 100,
    admin_user: dict = Depends(require_admin),
    docker: DockerManager = Depends(get_docker_manager)
):
    """Get container logs (last N lines)."""
    logs = await docker.get_logs(name, lines)
    return {"logs": logs, "lines": lines}


@router.websocket("/services/{name}/logs/stream")
async def stream_service_logs(
    websocket: WebSocket,
    name: str,
    docker: DockerManager = Depends(get_docker_manager)
):
    """
    Stream container logs in real-time via WebSocket.
    
    Note: WebSocket doesn't support auth middleware easily,
    so we'll check token manually.
    """
    await websocket.accept()
    
    try:
        # Get token from query params
        token = websocket.query_params.get("token")
        if not token:
            await websocket.send_text("Error: No auth token provided")
            await websocket.close()
            return
        
        # TODO: Validate token and check admin role
        # For now, skip validation (add later)
        
        # Stream logs
        async for log_line in docker.get_logs_stream(name):
            await websocket.send_text(log_line)
            await asyncio.sleep(0.1)  # Small delay to prevent overwhelming
            
    except WebSocketDisconnect:
        print(f"WebSocket disconnected for logs of {name}")
    except Exception as e:
        await websocket.send_text(f"Error: {str(e)}")
        await websocket.close()
