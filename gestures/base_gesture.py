"""
Base gesture class for all gesture types
"""

from abc import ABC, abstractmethod
from typing import Dict, Optional


class BaseGesture(ABC):
    """
    Abstract base class for all gestures
    """
    
    def __init__(self, name: str, gesture_type: str):
        """
        Initialize base gesture
        
        Args:
            name: Gesture name (e.g., "left_hand_x")
            gesture_type: Type of gesture ("movement", "event", or "state")
        """
        self.name = name
        self.type = gesture_type
        self.enabled = True
    
    @abstractmethod
    def process(self, features: Dict, timestamp: float) -> Optional[Dict]:
        """
        Process features and return gesture data
        
        Args:
            features: Extracted features from hand tracking
            timestamp: Current timestamp in seconds
        
        Returns:
            Dictionary with gesture data, or None if no output
        """
        raise NotImplementedError
