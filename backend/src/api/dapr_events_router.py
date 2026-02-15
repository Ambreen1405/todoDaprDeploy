from fastapi import APIRouter, Request
from typing import List, Dict, Any
from ..utils.logging import logger

router = APIRouter(tags=["Dapr Events"])


@router.get("/dapr/subscribe")
async def subscribe():
    """
    Dapr subscription endpoint - tells Dapr which topics this service wants to subscribe to
    """
    subscriptions = [
        {
            "pubsubname": "pubsub",
            "topic": "task.created",
            "route": "/events/task-created"
        },
        {
            "pubsubname": "pubsub",
            "topic": "task.updated", 
            "route": "/events/task-updated"
        },
        {
            "pubsubname": "pubsub",
            "topic": "task.deleted",
            "route": "/events/task-deleted"
        },
        {
            "pubsubname": "pubsub",
            "topic": "task.completed",
            "route": "/events/task-completed"
        }
    ]
    return subscriptions


@router.post("/events/task-created")
async def handle_task_created(request: Request):
    """
    Handle task.created events
    """
    try:
        event_data = await request.json()
        logger.info(f"Received task.created event: {event_data}")
        
        # Process the event - for now just log it
        # In a real implementation, you might want to store this in a separate analytics database,
        # send notifications, etc.
        
        return {"status": "SUCCESS"}
    except Exception as e:
        logger.error(f"Error processing task.created event: {str(e)}")
        return {"status": "ERROR", "message": str(e)}


@router.post("/events/task-updated")
async def handle_task_updated(request: Request):
    """
    Handle task.updated events
    """
    try:
        event_data = await request.json()
        logger.info(f"Received task.updated event: {event_data}")
        
        # Process the event - for now just log it
        
        return {"status": "SUCCESS"}
    except Exception as e:
        logger.error(f"Error processing task.updated event: {str(e)}")
        return {"status": "ERROR", "message": str(e)}


@router.post("/events/task-deleted")
async def handle_task_deleted(request: Request):
    """
    Handle task.deleted events
    """
    try:
        event_data = await request.json()
        logger.info(f"Received task.deleted event: {event_data}")
        
        # Process the event - for now just log it
        
        return {"status": "SUCCESS"}
    except Exception as e:
        logger.error(f"Error processing task.deleted event: {str(e)}")
        return {"status": "ERROR", "message": str(e)}


@router.post("/events/task-completed")
async def handle_task_completed(request: Request):
    """
    Handle task.completed events
    """
    try:
        event_data = await request.json()
        logger.info(f"Received task.completed event: {event_data}")
        
        # Process the event - for now just log it
        
        return {"status": "SUCCESS"}
    except Exception as e:
        logger.error(f"Error processing task.completed event: {str(e)}")
        return {"status": "ERROR", "message": str(e)}