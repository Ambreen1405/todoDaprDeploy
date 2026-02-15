"""
Dapr Caching Utilities
Provides caching functionality using Dapr state management
"""
from typing import Any, Optional
from .state_manager import state_manager
from ..logging import logger


class DaprCache:
    """
    Dapr-based caching utility for storing and retrieving cached data
    """
    
    @staticmethod
    async def get_user_cache_key(user_id: int) -> str:
        """Generate cache key for user profile"""
        return f"cache:user:{user_id}"
    
    @staticmethod
    async def get_task_list_cache_key(user_id: int) -> str:
        """Generate cache key for user's task list"""
        return f"cache:tasks:{user_id}"
    
    @classmethod
    async def get_cached_user(cls, user_id: int) -> Optional[Any]:
        """Get cached user profile"""
        cache_key = await cls.get_user_cache_key(user_id)
        try:
            cached_data = await state_manager.get_state(cache_key)
            if cached_data:
                logger.info(f"Retrieved cached user data for user_id: {user_id}")
            return cached_data
        except Exception as e:
            logger.error(f"Error retrieving cached user data for user_id {user_id}: {str(e)}")
            return None
    
    @classmethod
    async def cache_user(cls, user_id: int, user_data: Any) -> bool:
        """Cache user profile with 30-minute TTL"""
        cache_key = await cls.get_user_cache_key(user_id)
        try:
            success = await state_manager.save_state(cache_key, user_data, ttl_seconds=1800)  # 30 minutes
            if success:
                logger.info(f"Cached user data for user_id: {user_id}")
            return success
        except Exception as e:
            logger.error(f"Error caching user data for user_id {user_id}: {str(e)}")
            return False
    
    @classmethod
    async def get_cached_task_list(cls, user_id: int) -> Optional[Any]:
        """Get cached task list for user"""
        cache_key = await cls.get_task_list_cache_key(user_id)
        try:
            cached_data = await state_manager.get_state(cache_key)
            if cached_data:
                logger.info(f"Retrieved cached task list for user_id: {user_id}")
            return cached_data
        except Exception as e:
            logger.error(f"Error retrieving cached task list for user_id {user_id}: {str(e)}")
            return None
    
    @classmethod
    async def cache_task_list(cls, user_id: int, task_list: Any) -> bool:
        """Cache user's task list with 5-minute TTL"""
        cache_key = await cls.get_task_list_cache_key(user_id)
        try:
            success = await state_manager.save_state(cache_key, task_list, ttl_seconds=300)  # 5 minutes
            if success:
                logger.info(f"Cached task list for user_id: {user_id}")
            return success
        except Exception as e:
            logger.error(f"Error caching task list for user_id {user_id}: {str(e)}")
            return False
    
    @classmethod
    async def invalidate_user_cache(cls, user_id: int) -> bool:
        """Invalidate cached user data"""
        cache_key = await cls.get_user_cache_key(user_id)
        try:
            success = await state_manager.delete_state(cache_key)
            if success:
                logger.info(f"Invalidated cached user data for user_id: {user_id}")
            return success
        except Exception as e:
            logger.error(f"Error invalidating cached user data for user_id {user_id}: {str(e)}")
            return False
    
    @classmethod
    async def invalidate_task_list_cache(cls, user_id: int) -> bool:
        """Invalidate cached task list"""
        cache_key = await cls.get_task_list_cache_key(user_id)
        try:
            success = await state_manager.delete_state(cache_key)
            if success:
                logger.info(f"Invalidated cached task list for user_id: {user_id}")
            return success
        except Exception as e:
            logger.error(f"Error invalidating cached task list for user_id {user_id}: {str(e)}")
            return False