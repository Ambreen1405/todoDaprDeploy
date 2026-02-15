import uuid
import httpx
from datetime import datetime
from typing import Dict, Any, Optional
from ..logging import logger


class DaprEventPublisher:
    def __init__(self, dapr_http_port: str = "3500"):
        self.dapr_url = f"http://localhost:{dapr_http_port}"
    
    async def publish_event(self, topic: str, event_data: Dict[str, Any], pubsub_name: str = "pubsub") -> bool:
        """
        Publish an event to a Dapr pub/sub topic
        """
        try:
            # Create CloudEvent compliant payload
            cloud_event = {
                "specversion": "1.0",
                "type": topic,
                "source": "/backend/tasks",
                "id": str(uuid.uuid4()),
                "time": datetime.utcnow().isoformat() + "Z",
                "datacontenttype": "application/json",
                "data": event_data
            }
            
            # Publish to Dapr pub/sub
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.dapr_url}/v1.0/publish/{pubsub_name}/{topic}",
                    json=cloud_event,
                    timeout=10.0
                )
                
                if response.status_code == 200:
                    logger.info(f"Dapr event published successfully to topic '{topic}'")
                    return True
                else:
                    logger.error(f"Failed to publish Dapr event to topic '{topic}'. Status: {response.status_code}, Response: {response.text}")
                    return False
                    
        except Exception as e:
            logger.error(f"Error publishing Dapr event to topic '{topic}': {str(e)}")
            return False


# Global instance
event_publisher = DaprEventPublisher()


async def publish_task_created(task_id: int, user_id: int, title: str, description: Optional[str] = None):
    """Publish task.created event"""
    event_data = {
        "task_id": task_id,
        "user_id": user_id,
        "title": title,
        "description": description,
        "timestamp": datetime.utcnow().isoformat()
    }
    return await event_publisher.publish_event("task.created", event_data)


async def publish_task_updated(task_id: int, user_id: int, updated_fields: Dict[str, Any]):
    """Publish task.updated event"""
    event_data = {
        "task_id": task_id,
        "user_id": user_id,
        "updated_fields": updated_fields,
        "timestamp": datetime.utcnow().isoformat()
    }
    return await event_publisher.publish_event("task.updated", event_data)


async def publish_task_deleted(task_id: int, user_id: int):
    """Publish task.deleted event"""
    event_data = {
        "task_id": task_id,
        "user_id": user_id,
        "timestamp": datetime.utcnow().isoformat()
    }
    return await event_publisher.publish_event("task.deleted", event_data)


async def publish_task_completed(task_id: int, user_id: int):
    """Publish task.completed event"""
    event_data = {
        "task_id": task_id,
        "user_id": user_id,
        "timestamp": datetime.utcnow().isoformat()
    }
    return await event_publisher.publish_event("task.completed", event_data)