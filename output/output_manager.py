"""
Output Manager - Event dispatcher for gesture data
"""

import logging
from typing import Dict, Callable, Optional
from .callback_registry import CallbackRegistry

logger = logging.getLogger(__name__)


class OutputManager:
    """
    Manages output and event dispatching for gesture data
    """
    
    def __init__(self, config: Optional[dict] = None):
        """
        Initialize output manager
        
        Args:
            config: Configuration dictionary with output settings
        """
        if config is None:
            config = {}
        
        output_config = config.get('output', {})
        self.log_events = output_config.get('log_events', True)
        max_callback_time_ms = output_config.get('max_callback_time_ms', 10.0)
        
        self.callback_registry = CallbackRegistry(max_callback_time_ms)
        self.latest_values: Dict[str, Dict] = {}
    
    def register_callback(self, gesture_type: str, callback: Callable):
        """
        Register a callback for a gesture type
        
        Args:
            gesture_type: Type of gesture ('movement', 'event', or 'state')
            callback: Function to call when gesture data is available
        """
        self.callback_registry.register(gesture_type, callback)
    
    def emit(self, gesture_data: Dict):
        """
        Emit gesture data to registered callbacks
        
        Args:
            gesture_data: Dictionary with gesture information
        """
        if gesture_data is None:
            return
        
        gesture_type = gesture_data.get('type')
        gesture_name = gesture_data.get('name')
        
        if gesture_type is None or gesture_name is None:
            logger.warning("Gesture data missing 'type' or 'name'")
            return
        
        # Store latest value
        self.latest_values[gesture_name] = gesture_data
        
        # Log event if enabled
        if self.log_events:
            if gesture_type == 'movement':
                # Don't log every movement (too noisy)
                pass
            elif gesture_type == 'event':
                if gesture_data.get('triggered'):
                    logger.debug(f"EVENT: {gesture_name} triggered")
            elif gesture_type == 'state':
                if gesture_data.get('changed'):
                    logger.debug(
                        f"STATE: {gesture_name} changed from "
                        f"{gesture_data.get('previous_value')} to {gesture_data.get('value')}"
                    )
        
        # Invoke callbacks
        self.callback_registry.invoke(gesture_type, gesture_data)
    
    def get_latest(self, gesture_name: str) -> Optional[Dict]:
        """
        Get the most recent value for a gesture
        
        Args:
            gesture_name: Name of the gesture
        
        Returns:
            Most recent gesture data, or None if not available
        """
        return self.latest_values.get(gesture_name)
