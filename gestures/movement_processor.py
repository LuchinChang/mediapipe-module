"""
Movement gesture processor - Left Hand Y Position
"""
from typing import Dict, Optional
from .base_gesture import BaseGesture

class LeftHandXMovement(BaseGesture):
    """
    Tracks continuous left hand X position (horizontal movement)
    """

    def __init__(self):
        """Initialize left hand X movement gesture"""
        super().__init__("left_hand_x", "movement")
        self.current_value = 0.0

    def process(self, features: Dict, timestamp: float) -> Optional[Dict]:
        """
        Process left hand X position

        Args:
            features: Dictionary with extracted features including 'wrist_x'
            timestamp: Current timestamp in seconds

        Returns:
            Dictionary with movement data:
            {
                'type': 'movement',
                'name': 'left_hand_x',
                'value': float (0-1),
                'timestamp': float
            }
        """
        if not self.enabled:
            return None

        if not features.get('hand_visible', False):
            # Hand not visible, return last known value
            return {
                'type': 'movement',
                'name': self.name,
                'value': self.current_value,
                'timestamp': timestamp
            }

        # Get wrist X coordinate (already normalized 0-1 by MediaPipe)
        wrist_x = features.get('wrist_x', 0.0)

        # Ensure value is in 0-1 range
        wrist_x = max(0.0, min(1.0, wrist_x))

        self.current_value = wrist_x

        return {
            'type': 'movement',
            'name': self.name,
            'value': self.current_value,
            'timestamp': timestamp
        }

class LeftHandYMovement(BaseGesture):
    """Tracks continuous left hand Y position (vertical movement)"""
    
    def __init__(self):
        super().__init__("left_hand_y", "movement")
        self.current_value = 0.0
    
    def process(self, features: Dict, timestamp: float) -> Optional[Dict]:
        if not self.enabled:
            return None
        
        if not features.get('hand_visible', False):
            return {
                'type': 'movement',
                'name': self.name,
                'value': self.current_value,
                'timestamp': timestamp
            }
        
        wrist_y = features.get('wrist_y', 0.0)
        wrist_y = max(0.0, min(1.0, wrist_y))
        self.current_value = wrist_y
        
        return {
            'type': 'movement',
            'name': self.name,
            'value': self.current_value,
            'timestamp': timestamp
        }


"""
Movement gesture processor - Right Hand X Position
"""
from typing import Dict, Optional
from .base_gesture import BaseGesture

class RightHandXMovement(BaseGesture):
    """Tracks continuous right hand X position"""
    
    def __init__(self):
        super().__init__("right_hand_x", "movement")
        self.current_value = 0.0
    
    def process(self, features: Dict, timestamp: float) -> Optional[Dict]:
        if not self.enabled:
            return None
        
        if not features.get('right_hand_visible', False):
            return {
                'type': 'movement',
                'name': self.name,
                'value': self.current_value,
                'timestamp': timestamp
            }
        
        wrist_x = features.get('right_wrist_x', 0.0)
        wrist_x = max(0.0, min(1.0, wrist_x))
        self.current_value = wrist_x
        
        return {
            'type': 'movement',
            'name': self.name,
            'value': self.current_value,
            'timestamp': timestamp
        }


"""
Movement gesture processor - Right Hand Y Position
"""
from typing import Dict, Optional
from .base_gesture import BaseGesture

class RightHandYMovement(BaseGesture):
    """Tracks continuous right hand Y position"""
    
    def __init__(self):
        super().__init__("right_hand_y", "movement")
        self.current_value = 0.0
    
    def process(self, features: Dict, timestamp: float) -> Optional[Dict]:
        if not self.enabled:
            return None
        
        if not features.get('right_hand_visible', False):
            return {
                'type': 'movement',
                'name': self.name,
                'value': self.current_value,
                'timestamp': timestamp
            }
        
        wrist_y = features.get('right_wrist_y', 0.0)
        wrist_y = max(0.0, min(1.0, wrist_y))
        self.current_value = wrist_y
        
        return {
            'type': 'movement',
            'name': self.name,
            'value': self.current_value,
            'timestamp': timestamp
        }


"""
Movement gesture processor - Left Hand Pinch
"""
from typing import Dict, Optional
from .base_gesture import BaseGesture

class LeftHandPinchMovement(BaseGesture):
    """Tracks left hand thumb-index distance (pinch amount)"""
    
    def __init__(self):
        super().__init__("left_hand_pinch", "movement")
        self.current_value = 0.0
    
    def process(self, features: Dict, timestamp: float) -> Optional[Dict]:
        if not self.enabled:
            return None
        
        if not features.get('hand_visible', False):
            return {
                'type': 'movement',
                'name': self.name,
                'value': self.current_value,
                'timestamp': timestamp
            }
        
        # Normalized distance 0-1 where 0 is fully pinched, 1 is open
        pinch_distance = features.get('left_pinch_distance', 0.0)
        pinch_distance = max(0.0, min(1.0, pinch_distance))
        self.current_value = pinch_distance
        
        return {
            'type': 'movement',
            'name': self.name,
            'value': self.current_value,
            'timestamp': timestamp
        }


"""
Movement gesture processor - Right Hand Pinch
"""
from typing import Dict, Optional
from .base_gesture import BaseGesture

class RightHandPinchMovement(BaseGesture):
    """Tracks right hand thumb-index distance (pinch amount)"""
    
    def __init__(self):
        super().__init__("right_hand_pinch", "movement")
        self.current_value = 0.0
    
    def process(self, features: Dict, timestamp: float) -> Optional[Dict]:
        if not self.enabled:
            return None
        
        if not features.get('right_hand_visible', False):
            return {
                'type': 'movement',
                'name': self.name,
                'value': self.current_value,
                'timestamp': timestamp
            }
        
        pinch_distance = features.get('right_pinch_distance', 0.0)
        pinch_distance = max(0.0, min(1.0, pinch_distance))
        self.current_value = pinch_distance
        
        return {
            'type': 'movement',
            'name': self.name,
            'value': self.current_value,
            'timestamp': timestamp
        }


"""
Movement gesture processor - Distance Between Hands
"""
from typing import Dict, Optional
from .base_gesture import BaseGesture

class HandDistanceMovement(BaseGesture):
    """Tracks distance between both hands"""
    
    def __init__(self):
        super().__init__("hand_distance", "movement")
        self.current_value = 0.0
    
    def process(self, features: Dict, timestamp: float) -> Optional[Dict]:
        if not self.enabled:
            return None
        
        both_visible = features.get('hand_visible', False) and features.get('right_hand_visible', False)
        
        if not both_visible:
            return {
                'type': 'movement',
                'name': self.name,
                'value': self.current_value,
                'timestamp': timestamp
            }
        
        # Normalized 3D distance between hands
        distance = features.get('hands_distance', 0.0)
        distance = max(0.0, min(1.0, distance))
        self.current_value = distance
        
        return {
            'type': 'movement',
            'name': self.name,
            'value': self.current_value,
            'timestamp': timestamp
        }


"""
Movement gesture processor - Head Y Position
"""
from typing import Dict, Optional
from .base_gesture import BaseGesture

class HeadYMovement(BaseGesture):
    """Tracks head vertical position"""
    
    def __init__(self):
        super().__init__("head_y", "movement")
        self.current_value = 0.5  # Default to center
    
    def process(self, features: Dict, timestamp: float) -> Optional[Dict]:
        if not self.enabled:
            return None
        
        if not features.get('head_visible', False):
            return {
                'type': 'movement',
                'name': self.name,
                'value': self.current_value,
                'timestamp': timestamp
            }
        
        head_y = features.get('head_y', 0.5)
        head_y = max(0.0, min(1.0, head_y))
        self.current_value = head_y
        
        return {
            'type': 'movement',
            'name': self.name,
            'value': self.current_value,
            'timestamp': timestamp
        }


"""
Movement gesture processor - Head X Position
"""
from typing import Dict, Optional
from .base_gesture import BaseGesture

class HeadXMovement(BaseGesture):
    """Tracks head lateral position"""
    
    def __init__(self):
        super().__init__("head_x", "movement")
        self.current_value = 0.5  # Default to center
    
    def process(self, features: Dict, timestamp: float) -> Optional[Dict]:
        if not self.enabled:
            return None
        
        if not features.get('head_visible', False):
            return {
                'type': 'movement',
                'name': self.name,
                'value': self.current_value,
                'timestamp': timestamp
            }
        
        head_x = features.get('head_x', 0.5)
        head_x = max(0.0, min(1.0, head_x))
        self.current_value = head_x
        
        return {
            'type': 'movement',
            'name': self.name,
            'value': self.current_value,
            'timestamp': timestamp
        }


"""
Movement gesture processor - Hand Z Distance
"""
from typing import Dict, Optional
from .base_gesture import BaseGesture

class HandZMovement(BaseGesture):
    """Tracks hand depth (forward/backward from camera)"""
    
    def __init__(self, hand: str = "left"):
        """
        Args:
            hand: "left" or "right" to specify which hand to track
        """
        super().__init__(f"{hand}_hand_z", "movement")
        self.hand = hand
        self.current_value = 0.0
    
    def process(self, features: Dict, timestamp: float) -> Optional[Dict]:
        if not self.enabled:
            return None
        
        visibility_key = 'hand_visible' if self.hand == 'left' else 'right_hand_visible'
        if not features.get(visibility_key, False):
            return {
                'type': 'movement',
                'name': self.name,
                'value': self.current_value,
                'timestamp': timestamp
            }
        
        z_key = f'{self.hand}_wrist_z' if self.hand == 'left' else f'right_wrist_z'
        wrist_z = features.get(z_key, 0.0)
        wrist_z = max(0.0, min(1.0, wrist_z))
        self.current_value = wrist_z
        
        return {
            'type': 'movement',
            'name': self.name,
            'value': self.current_value,
            'timestamp': timestamp
        }