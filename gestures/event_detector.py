"""
Event detector - Left Hand Fist Close
"""

from typing import Dict, Optional
from .base_gesture import BaseGesture


class LeftHandFistCloseEvent(BaseGesture):
    """
    Detects fist close event with state machine logic
    """
    
    def __init__(self, hold_time_ms: int = 100, cooldown_ms: int = 500):
        """
        Initialize fist close event detector
        
        Args:
            hold_time_ms: Milliseconds to hold closed state before triggering
            cooldown_ms: Milliseconds to wait after trigger before detecting again
        """
        super().__init__("left_hand_fist_close", "event")
        self.state = "OPEN"  # States: OPEN, CLOSING, CLOSED, COOLDOWN
        self.state_start_time = None
        self.hold_time_ms = hold_time_ms
        self.cooldown_ms = cooldown_ms
    
    def process(self, features: Dict, timestamp: float) -> Optional[Dict]:
        """
        Process fist close event using state machine
        
        State transitions:
        OPEN (4-5 fingers) → CLOSING (2-3 fingers) → 
        CLOSED (0-1 fingers, held 100ms) → TRIGGER → 
        COOLDOWN (500ms) → OPEN
        
        Args:
            features: Dictionary with extracted features including 'fingers_extended'
            timestamp: Current timestamp in seconds
        
        Returns:
            Dictionary with event data when triggered:
            {
                'type': 'event',
                'name': 'left_hand_fist_close',
                'triggered': bool,
                'timestamp': float
            }
            or None if not triggered
        """
        if not self.enabled:
            return None
        
        if not features.get('hand_visible', False):
            # Hand not visible, reset to OPEN
            self.state = "OPEN"
            self.state_start_time = None
            return None
        
        # Get current finger count
        fingers = features.get('fingers_extended', 0)
        
        # State machine logic
        if self.state == "OPEN":
            if fingers <= 3:
                # Transition to CLOSING
                self.state = "CLOSING"
                self.state_start_time = timestamp
        
        elif self.state == "CLOSING":
            if fingers <= 1:
                # Transition to CLOSED
                self.state = "CLOSED"
                self.state_start_time = timestamp
            elif fingers >= 4:
                # Reopened, back to OPEN
                self.state = "OPEN"
                self.state_start_time = None
        
        elif self.state == "CLOSED":
            elapsed_ms = (timestamp - self.state_start_time) * 1000
            
            if elapsed_ms >= self.hold_time_ms:
                # TRIGGER EVENT
                self.state = "COOLDOWN"
                self.state_start_time = timestamp
                
                # Return triggered event
                return {
                    'type': 'event',
                    'name': self.name,
                    'triggered': True,
                    'timestamp': timestamp
                }
            elif fingers >= 2:
                # Opened before trigger, back to OPEN
                self.state = "OPEN"
                self.state_start_time = None
        
        elif self.state == "COOLDOWN":
            elapsed_ms = (timestamp - self.state_start_time) * 1000
            
            if elapsed_ms >= self.cooldown_ms:
                # Cooldown complete, back to OPEN
                self.state = "OPEN"
                self.state_start_time = None
        
        # No event triggered
        return None
