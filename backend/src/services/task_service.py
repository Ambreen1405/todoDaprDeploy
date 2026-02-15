from sqlmodel import Session, select
from fastapi import HTTPException, status
from typing import List, Optional
from datetime import datetime, timezone
import asyncio

from ..models.task import Task, TaskCreate, TaskUpdate
from ..models.user import User
from ..models.activity_log import ActivityActionEnum
from ..utils.logging import logger
from ..utils.activity_logger import log_activity
from ..utils.dapr.event_publisher import (
    publish_task_created, publish_task_updated, 
    publish_task_deleted, publish_task_completed
)
from ..utils.dapr.cache import DaprCache


def utcnow():
    return datetime.now(timezone.utc)


async def create_task(task_data: TaskCreate, user_id: int, db: Session) -> Task:
    """
    Create a new task for the specified user
    """
    try:
        # Validate task data
        if not task_data.title or len(task_data.title.strip()) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Task title is required"
            )

        if len(task_data.title) > 255:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Task title must be 255 characters or less"
            )

        if task_data.priority and task_data.priority not in ["low", "medium", "high"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Priority must be one of: low, medium, high"
            )

        # Create task with the provided user_id
        db_task = Task(
            title=task_data.title,
            description=task_data.description,
            completed=getattr(task_data, 'completed', False),
            priority=getattr(task_data, 'priority', 'medium'),
            due_date=getattr(task_data, 'due_date', None),
            recurring=getattr(task_data, 'recurring', 'none'),
            category=getattr(task_data, 'category', 'other'),
            user_id=user_id
        )

        db.add(db_task)
        db.commit()
        db.refresh(db_task)

        # Log the activity
        log_activity(
            db=db,
            user_id=user_id,
            action=ActivityActionEnum.TASK_CREATED,
            task_id=db_task.id,
            task_title=db_task.title
        )

        # Invalidate the cached task list for this user
        try:
            await DaprCache.invalidate_task_list_cache(user_id)
        except Exception as cache_error:
            logger.error(f"Failed to invalidate task list cache: {str(cache_error)}")

        # Publish task.created event
        try:
            # Run the async event publishing in a background task
            asyncio.create_task(publish_task_created(
                task_id=db_task.id,
                user_id=user_id,
                title=db_task.title,
                description=db_task.description
            ))
        except Exception as event_error:
            logger.error(f"Failed to publish task.created event: {str(event_error)}")

        logger.info(f"Task created with ID: {db_task.id} for user ID: {user_id}")
        return db_task
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"Unexpected error during task creation: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred during task creation"
        )


async def get_tasks(
    user_id: int,
    db: Session,
    skip: int = 0,
    limit: int = 100,
    completed: Optional[bool] = None,
    priority: Optional[str] = None,
    sort_by: str = "created_at",
    sort_order: str = "desc"
) -> List[Task]:
    """
    Get all tasks for the specified user with optional filtering, sorting, and pagination
    """
    # Try to get from cache first
    if skip == 0 and limit >= 100 and completed is None and priority is None and sort_by == "created_at" and sort_order == "desc":
        # Only use cache for default parameters (getting all tasks, unfiltered)
        cached_tasks = await DaprCache.get_cached_task_list(user_id)
        if cached_tasks is not None:
            logger.info(f"Retrieved {len(cached_tasks)} tasks from cache for user ID: {user_id}")
            return cached_tasks

    query = select(Task).where(Task.user_id == user_id)

    # Apply filters
    if completed is not None:
        query = query.where(Task.completed == completed)

    if priority is not None:
        query = query.where(Task.priority == priority)

    # Apply sorting
    if sort_by == "created_at":
        if sort_order == "asc":
            query = query.order_by(Task.created_at.asc())
        else:
            query = query.order_by(Task.created_at.desc())
    elif sort_by == "updated_at":
        if sort_order == "asc":
            query = query.order_by(Task.updated_at.asc())
        else:
            query = query.order_by(Task.updated_at.desc())
    elif sort_by == "title":
        if sort_order == "asc":
            query = query.order_by(Task.title.asc())
        else:
            query = query.order_by(Task.title.desc())
    elif sort_by == "priority":
        if sort_order == "asc":
            query = query.order_by(Task.priority.asc())
        else:
            query = query.order_by(Task.priority.desc())
    elif sort_by == "due_date":
        if sort_order == "asc":
            query = query.order_by(Task.due_date.asc())
        else:
            query = query.order_by(Task.due_date.desc())
    elif sort_by == "completed":
        if sort_order == "asc":
            query = query.order_by(Task.completed.asc())
        else:
            query = query.order_by(Task.completed.desc())

    # Apply pagination
    query_with_pagination = query.offset(skip).limit(limit)
    tasks = db.exec(query_with_pagination).all()

    # Cache the result if it's the default query (no filters)
    if skip == 0 and limit >= 100 and completed is None and priority is None and sort_by == "created_at" and sort_order == "desc":
        await DaprCache.cache_task_list(user_id, tasks)

    logger.info(f"Retrieved {len(tasks)} tasks for user ID: {user_id}")
    return tasks


async def get_task_by_id(task_id: int, user_id: int, db: Session) -> Optional[Task]:
    """
    Get a specific task by ID if it belongs to the specified user
    """
    try:
        task = db.exec(
            select(Task)
            .where(Task.id == task_id)
            .where(Task.user_id == user_id)
        ).first()

        if task:
            logger.info(f"Retrieved task ID: {task_id} for user ID: {user_id}")
        else:
            logger.info(f"Task ID: {task_id} not found for user ID: {user_id}")

        return task
    except Exception as e:
        logger.error(f"Unexpected error during task retrieval: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred during task retrieval"
        )


async def update_task(task_id: int, task_data: TaskUpdate, user_id: int, db: Session) -> Optional[Task]:
    """
    Update a task if it belongs to the specified user
    """
    try:
        db_task = get_task_by_id(task_id, user_id, db)

        if not db_task:
            logger.warning(f"Attempt to update non-existent task ID: {task_id} for user ID: {user_id}")
            return None

        # Validate update data if provided
        if task_data.title and len(task_data.title) > 255:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Task title must be 255 characters or less"
            )

        if task_data.priority and task_data.priority not in ["low", "medium", "high"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Priority must be one of: low, medium, high"
            )

        # Store original values for activity logging
        original_completed = db_task.completed
        original_title = db_task.title

        # Store original values for event publishing
        original_values = {
            'title': db_task.title,
            'description': db_task.description,
            'completed': db_task.completed,
            'priority': db_task.priority,
            'due_date': db_task.due_date,
            'recurring': db_task.recurring,
            'category': db_task.category
        }

        # Update only the fields that are provided
        update_data = task_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_task, field, value)

        # Update the updated_at timestamp
        db_task.updated_at = utcnow()

        db.add(db_task)
        db.commit()
        db.refresh(db_task)

        # Determine the type of update and log the activity
        action = ActivityActionEnum.TASK_UPDATED

        # Check if completed field was provided in the update by checking if it's in the dict with exclude_unset=True
        update_data = task_data.dict(exclude_unset=True)
        if 'completed' in update_data and task_data.completed != original_completed:
            action = ActivityActionEnum.TASK_COMPLETED if task_data.completed else ActivityActionEnum.TASK_UNCOMPLETED

        log_activity(
            db=db,
            user_id=user_id,
            action=action,
            task_id=db_task.id,
            task_title=original_title
        )

        # Invalidate the cached task list for this user
        try:
            await DaprCache.invalidate_task_list_cache(user_id)
        except Exception as cache_error:
            logger.error(f"Failed to invalidate task list cache: {str(cache_error)}")

        # Publish appropriate event based on the update
        try:
            # Check if task was completed
            if 'completed' in update_data and task_data.completed and not original_completed:
                # Task was marked as completed
                asyncio.create_task(publish_task_completed(
                    task_id=db_task.id,
                    user_id=user_id
                ))
            else:
                # Regular task update
                # Prepare updated fields for event
                updated_fields = {}
                for field, new_value in update_data.items():
                    if field in original_values and original_values[field] != new_value:
                        updated_fields[field] = new_value
                
                if updated_fields:  # Only publish if there are actual changes
                    asyncio.create_task(publish_task_updated(
                        task_id=db_task.id,
                        user_id=user_id,
                        updated_fields=updated_fields
                    ))
        except Exception as event_error:
            logger.error(f"Failed to publish task update event: {str(event_error)}")

        logger.info(f"Updated task ID: {task_id} for user ID: {user_id}")
        return db_task
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"Unexpected error during task update: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred during task update"
        )


async def delete_task(task_id: int, user_id: int, db: Session) -> bool:
    """
    Delete a task if it belongs to the specified user
    """
    try:
        db_task = get_task_by_id(task_id, user_id, db)

        if not db_task:
            logger.warning(f"Attempt to delete non-existent task ID: {task_id} for user ID: {user_id}")
            return False

        # Store task details before deletion for activity logging
        task_title = db_task.title
        task_id_to_log = db_task.id

        # Log the activity BEFORE deleting the task, so the activity can reference the task
        log_activity(
            db=db,
            user_id=user_id,
            action=ActivityActionEnum.TASK_DELETED,
            task_id=task_id_to_log,
            task_title=task_title
        )

        # Invalidate the cached task list for this user
        try:
            await DaprCache.invalidate_task_list_cache(user_id)
        except Exception as cache_error:
            logger.error(f"Failed to invalidate task list cache: {str(cache_error)}")

        # Publish task.deleted event BEFORE deleting the task
        try:
            asyncio.create_task(publish_task_deleted(
                task_id=task_id_to_log,
                user_id=user_id
            ))
        except Exception as event_error:
            logger.error(f"Failed to publish task.deleted event: {str(event_error)}")

        # Delete the task after logging the activity
        db.delete(db_task)
        db.commit()

        logger.info(f"Deleted task ID: {task_id} for user ID: {user_id}")
        return True
    except Exception as e:
        logger.error(f"Unexpected error during task deletion: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred during task deletion"
        )