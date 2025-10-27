"""
State detector - Left Hand Finger Count
"""

from typing import Dict, Optional
from .base_gesture import BaseGesture


class LeftHandFingerCountState(BaseGesture):
    """
    Detects discrete finger count state (0-5 fingers extended)
    """
    
    def __init__(self, hysteresis_ms: int = 200):
        """
        Initialize finger count state detector
        
        Args:
            hysteresis_ms: Milliseconds to wait before confirming state change
        """
        super().__init__("left_hand_finger_count", "state")
        self.current_state = 0
        self.pending_state = None
        self.state_start_time = None
        self.hysteresis_ms = hysteresis_ms
    
    def process(self, features: Dict, timestamp: float) -> Optional[Dict]:
        """
        Process finger count state
        
        Args:
            features: Dictionary with extracted features including 'fingers_extended'
            timestamp: Current timestamp in seconds
        
        Returns:
            Dictionary with state data:
            {
                'type': 'state',
                'name': 'left_hand_finger_count',
                'value': int (0-5),
                'previous_value': int,
                'changed': bool,
                'timestamp': float
            }
        """
        if not self.enabled:
            return None
        
        if not features.get('hand_visible', False):
            # Hand not visible, keep current state
            return {
                'type': 'state',
                'name': self.name,
                'value': self.current_state,
                'previous_value': self.current_state,
                'changed': False,
                'timestamp': timestamp
            }
        
        # Get current finger count
        finger_count = features.get('fingers_extended', 0)
        
        # Check if state is different from current
        if finger_count != self.current_state:
            # New state detected
            if self.pending_state != finger_count:
                # This is a new pending state, start timer
                self.pending_state = finger_count
                self.state_start_time = timestamp
            else:
                # Same pending state, check if hysteresis period has passed
                elapsed_ms = (timestamp - self.state_start_time) * 1000
                
                if elapsed_ms >= self.hysteresis_ms:
                    # Confirm state change
                    previous_state = self.current_state
                    self.current_state = finger_count
                    self.pending_state = None
                    self.state_start_time = None
                    
                    return {
                        'type': 'state',
                        'name': self.name,
                        'value': self.current_state,
                        'previous_value': previous_state,
                        'changed': True,
                        'timestamp': timestamp
                    }
        else:
            # State matches current, reset pending
            self.pending_state = None
            self.state_start_time = None
        
        # No change
        return {
            'type': 'state',
            'name': self.name,
            'value': self.current_state,
            'previous_value': self.current_state,
            'changed': False,
            'timestamp': timestamp
        }
