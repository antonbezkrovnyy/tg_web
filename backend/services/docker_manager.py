"""Docker management service for admin panel."""

import docker
from docker.errors import DockerException, NotFound, APIError
from typing import List, Dict, Optional
import asyncio
from datetime import datetime


class DockerManager:
    """Service to manage Docker containers."""
    
    def __init__(self):
        try:
            self.client = docker.from_env()
            # Test connection
            self.client.ping()
            print("✓ Connected to Docker daemon")
        except DockerException as e:
            print(f"✗ Failed to connect to Docker: {e}")
            self.client = None
    
    def _format_uptime(self, started_at: str) -> str:
        """Format container uptime."""
        try:
            started = datetime.fromisoformat(started_at.replace('Z', '+00:00'))
            uptime = datetime.now(started.tzinfo) - started
            
            days = uptime.days
            hours, remainder = divmod(uptime.seconds, 3600)
            minutes, _ = divmod(remainder, 60)
            
            if days > 0:
                return f"{days}d {hours}h {minutes}m"
            elif hours > 0:
                return f"{hours}h {minutes}m"
            else:
                return f"{minutes}m"
        except:
            return "N/A"
    
    def _format_memory(self, bytes_value: int) -> str:
        """Format memory size."""
        if bytes_value < 1024:
            return f"{bytes_value}B"
        elif bytes_value < 1024 * 1024:
            return f"{bytes_value / 1024:.1f}KB"
        elif bytes_value < 1024 * 1024 * 1024:
            return f"{bytes_value / (1024 * 1024):.1f}MB"
        else:
            return f"{bytes_value / (1024 * 1024 * 1024):.2f}GB"
    
    async def list_services(self) -> List[Dict]:
        """List all Docker containers (services)."""
        if not self.client:
            return []
        
        try:
            containers = self.client.containers.list(all=True)
            services = []
            
            for container in containers:
                # Get stats (non-streaming, single snapshot)
                try:
                    stats = container.stats(stream=False)
                    
                    # Calculate CPU percentage
                    cpu_delta = stats['cpu_stats']['cpu_usage']['total_usage'] - \
                                stats['precpu_stats']['cpu_usage']['total_usage']
                    system_delta = stats['cpu_stats']['system_cpu_usage'] - \
                                   stats['precpu_stats']['system_cpu_usage']
                    cpu_percent = 0.0
                    if system_delta > 0 and cpu_delta > 0:
                        cpu_count = stats['cpu_stats'].get('online_cpus', 1)
                        cpu_percent = (cpu_delta / system_delta) * cpu_count * 100.0
                    
                    # Memory usage
                    memory_usage = stats['memory_stats'].get('usage', 0)
                    memory_limit = stats['memory_stats'].get('limit', 0)
                    memory_percent = 0.0
                    if memory_limit > 0:
                        memory_percent = (memory_usage / memory_limit) * 100.0
                    
                except Exception as e:
                    print(f"Failed to get stats for {container.name}: {e}")
                    cpu_percent = 0.0
                    memory_usage = 0
                    memory_percent = 0.0
                
                # Get uptime
                started_at = container.attrs['State']['StartedAt']
                uptime = self._format_uptime(started_at) if container.status == "running" else "N/A"
                
                services.append({
                    "id": container.id[:12],
                    "name": container.name,
                    "status": container.status,
                    "image": container.image.tags[0] if container.image.tags else "unknown",
                    "uptime": uptime,
                    "cpu_percent": round(cpu_percent, 2),
                    "memory_usage": self._format_memory(memory_usage),
                    "memory_percent": round(memory_percent, 2),
                    "ports": container.attrs['NetworkSettings']['Ports'] or {},
                })
            
            return services
            
        except DockerException as e:
            print(f"Error listing containers: {e}")
            return []
    
    async def get_service(self, name: str) -> Optional[Dict]:
        """Get single service info."""
        if not self.client:
            return None
        
        try:
            container = self.client.containers.get(name)
            return {
                "id": container.id[:12],
                "name": container.name,
                "status": container.status,
                "image": container.image.tags[0] if container.image.tags else "unknown",
            }
        except NotFound:
            return None
        except DockerException as e:
            print(f"Error getting container {name}: {e}")
            return None
    
    async def start_service(self, name: str) -> Dict:
        """Start a container."""
        if not self.client:
            raise Exception("Docker client not available")
        
        try:
            container = self.client.containers.get(name)
            container.start()
            
            # Wait a bit for startup
            await asyncio.sleep(1)
            
            return {
                "success": True,
                "message": f"Service {name} started",
                "status": container.status
            }
        except NotFound:
            raise Exception(f"Container {name} not found")
        except APIError as e:
            raise Exception(f"Failed to start {name}: {e.explanation}")
    
    async def stop_service(self, name: str) -> Dict:
        """Stop a container."""
        if not self.client:
            raise Exception("Docker client not available")
        
        try:
            container = self.client.containers.get(name)
            container.stop(timeout=10)
            
            return {
                "success": True,
                "message": f"Service {name} stopped",
                "status": "stopped"
            }
        except NotFound:
            raise Exception(f"Container {name} not found")
        except APIError as e:
            raise Exception(f"Failed to stop {name}: {e.explanation}")
    
    async def restart_service(self, name: str) -> Dict:
        """Restart a container."""
        if not self.client:
            raise Exception("Docker client not available")
        
        try:
            container = self.client.containers.get(name)
            container.restart(timeout=10)
            
            # Wait a bit for restart
            await asyncio.sleep(2)
            
            return {
                "success": True,
                "message": f"Service {name} restarted",
                "status": container.status
            }
        except NotFound:
            raise Exception(f"Container {name} not found")
        except APIError as e:
            raise Exception(f"Failed to restart {name}: {e.explanation}")
    
    async def get_logs(self, name: str, lines: int = 100) -> str:
        """Get container logs."""
        if not self.client:
            return "Docker client not available"
        
        try:
            container = self.client.containers.get(name)
            logs = container.logs(tail=lines, timestamps=True).decode('utf-8', errors='replace')
            return logs
        except NotFound:
            return f"Container {name} not found"
        except DockerException as e:
            return f"Error getting logs: {str(e)}"
    
    async def get_logs_stream(self, name: str):
        """Get streaming logs (generator)."""
        if not self.client:
            yield "Docker client not available"
            return
        
        try:
            container = self.client.containers.get(name)
            for log in container.logs(stream=True, follow=True, timestamps=True):
                yield log.decode('utf-8', errors='replace')
        except NotFound:
            yield f"Container {name} not found"
        except DockerException as e:
            yield f"Error streaming logs: {str(e)}"


# Global Docker manager instance
docker_manager = DockerManager()


def get_docker_manager() -> DockerManager:
    """Dependency to get Docker manager."""
    return docker_manager
