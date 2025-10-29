"""
Event detector 
"""

from typing import Dict, Optional
from .base_gesture import BaseGesture
from common.types import Hand, HandFeatureData, AllFeatureData

class HandFistCloseEvent(BaseGesture):
    """Detects fist close for either hand"""
    
    def __init__(self, hand: Hand, hold_time_ms: int = 100, cooldown_ms: int = 500):
        super().__init__(f"{hand.value}_hand_fist_close", "event")
        self.hand = hand
        self.state = "OPEN"
        self.state_start_time = None
        self.hold_time_ms = hold_time_ms
        self.cooldown_ms = cooldown_ms
    
    def process(self, features: AllFeatureData, timestamp: float) -> Optional[Dict]:
        hands = features.hands
        hand_features = hands.left if self.hand == Hand.LEFT else hands.right
        
        if not self.enabled or not hand_features.visible:
            self.state = "OPEN"
            self.state_start_time = None
            return None
        
        fingers = hand_features.fingers_extended
        
        if self.state == "OPEN":
            if fingers <= 3:
                self.state = "CLOSING"
                self.state_start_time = timestamp
        
        elif self.state == "CLOSING":
            if fingers < 1:
                self.state = "CLOSED"
                self.state_start_time = timestamp
            elif fingers >= 4:
                self.state = "OPEN"
                self.state_start_time = None
        
        elif self.state == "CLOSED":
            elapsed_ms = (timestamp - self.state_start_time) * 1000
            if elapsed_ms >= self.hold_time_ms:
                self.state = "COOLDOWN"
                self.state_start_time = timestamp
                return {
                    'type': 'event',
                    'name': self.name,
                    'triggered': True,
                    'timestamp': timestamp
                }
            elif fingers >= 2:
                self.state = "OPEN"
                self.state_start_time = None
        
        elif self.state == "COOLDOWN":
            elapsed_ms = (timestamp - self.state_start_time) * 1000
            if elapsed_ms >= self.cooldown_ms:
                self.state = "OPEN"
                self.state_start_time = None
        
        return None


class HandPinchEvent(BaseGesture):
    """Detects pinch for either hand using normalized pinch value"""
    
    def __init__(self, hand: Hand, threshold: float = 0.08,
                 hold_time_ms: int = 100, cooldown_ms: int = 500):
        super().__init__(f"{hand.value}_hand_pinch_event", "event")
        self.hand = hand
        self.state = "OPEN"
        self.state_start_time = None
        self.threshold = threshold  # Normalized 0-1 (0=closed, 1=open)
        self.hold_time_ms = hold_time_ms
        self.cooldown_ms = cooldown_ms
    
    def process(self, features: AllFeatureData, timestamp: float) -> Optional[Dict]:
        hands = features.hands
        hand_features = hands.left if self.hand == Hand.LEFT else hands.right
        
        if not self.enabled or not hand_features.visible:
            self.state = "OPEN"
            self.state_start_time = None
            return None
        
        # Get normalized pinch value (0=pinched, 1=open)
        pinch = hand_features.pinch_distance
        
        if self.state == "OPEN":
            if pinch < self.threshold * 1.5:
                self.state = "CLOSING"
                self.state_start_time = timestamp
        
        elif self.state == "CLOSING":
            if pinch < self.threshold:
                self.state = "PINCHED"
                self.state_start_time = timestamp
            elif pinch > self.threshold * 2:
                self.state = "OPEN"
                self.state_start_time = None
        
        elif self.state == "PINCHED":
            elapsed_ms = (timestamp - self.state_start_time) * 1000
            if elapsed_ms >= self.hold_time_ms:
                self.state = "COOLDOWN"
                self.state_start_time = timestamp
                return {
                    'type': 'event',
                    'name': self.name,
                    'triggered': True,
                    'timestamp': timestamp,
                    'pinch_value': pinch
                }
            elif pinch > self.threshold * 1.5:
                self.state = "OPEN"
                self.state_start_time = None
        
        elif self.state == "COOLDOWN":
            elapsed_ms = (timestamp - self.state_start_time) * 1000
            if elapsed_ms >= self.cooldown_ms:
                self.state = "OPEN"
                self.state_start_time = None
        
        return None

class EyebrowFlashEvent(BaseGesture):
    """Detects quick eyebrow raise"""
    
    def __init__(self, raise_threshold: float = 0.02, hold_time_ms: int = 100, cooldown_ms: int = 500):
        super().__init__("eyebrow_flash", "event")
        self.state = "NEUTRAL"
        self.state_start_time = None
        self.baseline_height = None
        self.raise_threshold = raise_threshold
        self.hold_time_ms = hold_time_ms
        self.cooldown_ms = cooldown_ms
    
    def process(self, features: AllFeatureData, timestamp: float) -> Optional[Dict]:
        head_features = features.head

        if not self.enabled or not head_features.face_visible:
            self.state = "NEUTRAL"
            self.state_start_time = None
            self.baseline_height = None
            return None
        
        eyebrow_height = head_features.eyebrow_height
        
        if eyebrow_height is None:
            return None
        
        # Establish baseline
        if self.baseline_height is None:
            self.baseline_height = eyebrow_height
            return None
        
        # Update baseline slowly when neutral
        if self.state == "NEUTRAL":
            self.baseline_height = 0.95 * self.baseline_height + 0.05 * eyebrow_height
        
        height_delta = eyebrow_height - self.baseline_height
        
        if self.state == "NEUTRAL":
            if height_delta > self.raise_threshold:
                self.state = "RAISED"
                self.state_start_time = timestamp
        
        elif self.state == "RAISED":
            elapsed_ms = (timestamp - self.state_start_time) * 1000
            if elapsed_ms >= self.hold_time_ms:
                self.state = "COOLDOWN"
                self.state_start_time = timestamp
                return {
                    'type': 'event',
                    'name': self.name,
                    'triggered': True,
                    'timestamp': timestamp,
                    'height_delta': height_delta
                }
            elif height_delta < self.raise_threshold * 0.5:
                self.state = "NEUTRAL"
                self.state_start_time = None
        
        elif self.state == "COOLDOWN":
            elapsed_ms = (timestamp - self.state_start_time) * 1000
            if elapsed_ms >= self.cooldown_ms:
                self.state = "NEUTRAL"
                self.state_start_time = None
        
        return None

class MouthOpenEvent(BaseGesture):
    """Detects quick mouth open gesture"""
    
    def __init__(self, open_threshold: float = 0.2, hold_time_ms: int = 100, cooldown_ms: int = 500):
        super().__init__("mouth_open", "event")
        self.state = "CLOSED"
        self.state_start_time = None
        self.open_threshold = open_threshold
        self.hold_time_ms = hold_time_ms
        self.cooldown_ms = cooldown_ms
    
    def process(self, features: AllFeatureData, timestamp: float) -> Optional[Dict]:
        head_features = features.head
        
        if not self.enabled or not head_features.face_visible:
            self.state = "CLOSED"
            self.state_start_time = None
            return None
        
        mouth_aspect_ratio = head_features.mouth_aspect_ratio
        
        if mouth_aspect_ratio is None:
            return None
        
        if self.state == "CLOSED":
            if mouth_aspect_ratio > self.open_threshold:
                self.state = "OPENING"
                self.state_start_time = timestamp
        
        elif self.state == "OPENING":
            if mouth_aspect_ratio > self.open_threshold * 1.2:
                self.state = "OPEN"
                self.state_start_time = timestamp
            elif mouth_aspect_ratio < self.open_threshold * 0.8:
                self.state = "CLOSED"
                self.state_start_time = None
        
        elif self.state == "OPEN":
            elapsed_ms = (timestamp - self.state_start_time) * 1000
            if elapsed_ms >= self.hold_time_ms:
                self.state = "COOLDOWN"
                self.state_start_time = timestamp
                return {
                    'type': 'event',
                    'name': self.name,
                    'triggered': True,
                    'timestamp': timestamp,
                    'mouth_aspect_ratio': mouth_aspect_ratio
                }
            elif mouth_aspect_ratio < self.open_threshold:
                self.state = "CLOSED"
                self.state_start_time = None
        
        elif self.state == "COOLDOWN":
            elapsed_ms = (timestamp - self.state_start_time) * 1000
            if elapsed_ms >= self.cooldown_ms:
                self.state = "CLOSED"
                self.state_start_time = None
        
        return None
