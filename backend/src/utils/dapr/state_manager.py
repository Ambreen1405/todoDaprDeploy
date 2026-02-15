import httpx
from typing import Any, Optional, Dict
from ..logging import logger


class DaprStateManager:
    def __init__(self, dapr_http_port: str = "3500", state_store_name: str = "statestore"):
        self.dapr_url = f"http://localhost:{dapr_http_port}"
        self.state_store_name = state_store_name

    async def save_state(self, key: str, value: Any, ttl_seconds: Optional[int] = None) -> bool:
        """
        Save state to Dapr state store
        """
        try:
            metadata = {"ttlInSeconds": str(ttl_seconds)} if ttl_seconds else {}
            state_data = [{"key": key, "value": value, "metadata": metadata}]
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.dapr_url}/v1.0/state/{self.state_store_name}",
                    json=state_data,
                    timeout=10.0
                )
                
                if response.status_code == 204:
                    logger.info(f"State saved successfully with key '{key}'")
                    return True
                else:
                    logger.error(f"Failed to save state with key '{key}'. Status: {response.status_code}, Response: {response.text}")
                    return False
        except Exception as e:
            logger.error(f"Error saving state with key '{key}': {str(e)}")
            return False

    async def get_state(self, key: str) -> Optional[Any]:
        """
        Get state from Dapr state store
        """
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.dapr_url}/v1.0/state/{self.state_store_name}/{key}",
                    timeout=10.0
                )
                
                if response.status_code == 204:
                    # No content means key doesn't exist
                    return None
                elif response.status_code == 200:
                    logger.info(f"State retrieved successfully with key '{key}'")
                    return response.json()
                else:
                    logger.error(f"Failed to get state with key '{key}'. Status: {response.status_code}, Response: {response.text}")
                    return None
        except Exception as e:
            logger.error(f"Error getting state with key '{key}': {str(e)}")
            return None

    async def delete_state(self, key: str) -> bool:
        """
        Delete state from Dapr state store
        """
        try:
            async with httpx.AsyncClient() as client:
                response = await client.delete(
                    f"{self.dapr_url}/v1.0/state/{self.state_store_name}/{key}",
                    timeout=10.0
                )
                
                if response.status_code == 204:
                    logger.info(f"State deleted successfully with key '{key}'")
                    return True
                else:
                    logger.error(f"Failed to delete state with key '{key}'. Status: {response.status_code}, Response: {response.text}")
                    return False
        except Exception as e:
            logger.error(f"Error deleting state with key '{key}': {str(e)}")
            return False

    async def bulk_get_state(self, keys: list[str]) -> Dict[str, Any]:
        """
        Get multiple states from Dapr state store
        """
        try:
            payload = {"keys": keys, "parallelism": 10}
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.dapr_url}/v1.0/state/{self.state_store_name}/bulk",
                    json=payload,
                    timeout=10.0
                )
                
                if response.status_code == 200:
                    logger.info(f"Bulk state retrieved successfully for {len(keys)} keys")
                    result = {}
                    for item in response.json():
                        if "data" in item:
                            result[item["key"]] = item["data"]
                        else:
                            result[item["key"]] = None
                    return result
                else:
                    logger.error(f"Failed to bulk get state. Status: {response.status_code}, Response: {response.text}")
                    return {}
        except Exception as e:
            logger.error(f"Error bulk getting state: {str(e)}")
            return {}


# Global instance
state_manager = DaprStateManager()