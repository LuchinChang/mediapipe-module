"""
Callback registry for managing user callbacks
"""

import logging
from typing import Callable, List, Dict

logger = logging.getLogger(__name__)


class CallbackRegistry:
    """
    Manages callback registration and invocation
    """
    
    def __init__(self, max_callback_time_ms: float = 10.0):
        """
        Initialize callback registry
        
        Args:
            max_callback_time_ms: Maximum time a callback should take (for warnings)
        """
        self.callbacks: Dict[str, List[Callable]] = {
            'movement': [],
            'event': [],
            'state': []
        }
        self.max_callback_time_ms = max_callback_time_ms
    
    def register(self, gesture_type: str, callback: Callable):
        """
        Register a callback for a gesture type
        
        Args:
            gesture_type: Type of gesture ('movement', 'event', or 'state')
            callback: Function to call when gesture data is available
        """
        if gesture_type not in self.callbacks:
            logger.warning(f"Unknown gesture type: {gesture_type}")
            return
        
        self.callbacks[gesture_type].append(callback)
        logger.debug(f"Registered callback for {gesture_type}")
    
    def invoke(self, gesture_type: str, data: Dict):
        """
        Invoke all callbacks for a gesture type
        
        Args:
            gesture_type: Type of gesture
            data: Gesture data to pass to callbacks
        """
        if gesture_type not in self.callbacks:
            return
        
        import time
        
        for callback in self.callbacks[gesture_type]:
            try:
                start_time = time.time()
                callback(data)
                elapsed_ms = (time.time() - start_time) * 1000
                
                if elapsed_ms > self.max_callback_time_ms:
                    logger.warning(
                        f"Callback for {gesture_type} took {elapsed_ms:.1f}ms "
                        f"(max: {self.max_callback_time_ms}ms)"
                    )
            except Exception as e:
                logger.error(f"Error in {gesture_type} callback: {e}")
