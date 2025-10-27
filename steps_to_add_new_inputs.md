# Guide: Adding New Gestures to the Concordia Gesture Module

## Step 1: Create Gesture Class

Create a new file in `gestures/` directory:

**For Movement Gestures** (continuous 0-1 values):
```python
# gestures/your_movement.py
from typing import Dict, Optional
from .base_gesture import BaseGesture

class YourMovement(BaseGesture):
    def __init__(self):
        super().__init__("gesture_name", "movement")
        self.current_value = 0.0
    
    def process(self, features: Dict, timestamp: float) -> Optional[Dict]:
        if not self.enabled:
            return None
        
        # Check if data is available
        if not features.get('required_visibility_key', False):
            return {
                'type': 'movement',
                'name': self.name,
                'value': self.current_value,
                'timestamp': timestamp
            }
        
        # Extract and normalize value
        value = features.get('your_feature_key', 0.0)
        value = max(0.0, min(1.0, value))
        self.current_value = value
        
        return {
            'type': 'movement',
            'name': self.name,
            'value': self.current_value,
            'timestamp': timestamp
        }
```

**For State Gestures** (discrete values with hysteresis):
```python
# gestures/your_state.py
from typing import Dict, Optional
from .base_gesture import BaseGesture

class YourState(BaseGesture):
    def __init__(self, hysteresis_ms: int = 200):
        super().__init__("state_name", "state")
        self.hysteresis_ms = hysteresis_ms
        self.current_value = 0
        self.candidate_value = 0
        self.candidate_timestamp = 0.0
    
    def process(self, features: Dict, timestamp: float) -> Optional[Dict]:
        if not self.enabled:
            return None
        
        # Detect new state value
        new_value = self._detect_state(features)
        
        # Hysteresis logic
        if new_value != self.current_value:
            if new_value == self.candidate_value:
                elapsed_ms = (timestamp - self.candidate_timestamp) * 1000
                if elapsed_ms >= self.hysteresis_ms:
                    old_value = self.current_value
                    self.current_value = new_value
                    return {
                        'type': 'state',
                        'name': self.name,
                        'value': self.current_value,
                        'previous_value': old_value,
                        'changed': True,
                        'timestamp': timestamp
                    }
            else:
                self.candidate_value = new_value
                self.candidate_timestamp = timestamp
        
        return {
            'type': 'state',
            'name': self.name,
            'value': self.current_value,
            'changed': False,
            'timestamp': timestamp
        }
    
    def _detect_state(self, features: Dict) -> int:
        # Your state detection logic
        return features.get('your_state_key', 0)
```

**For Event Gestures** (one-shot triggers):
```python
# gestures/your_event.py
from typing import Dict, Optional
from .base_gesture import BaseGesture

class YourEvent(BaseGesture):
    def __init__(self, hold_time_ms: int = 100, cooldown_ms: int = 500):
        super().__init__("event_name", "event")
        self.hold_time_ms = hold_time_ms
        self.cooldown_ms = cooldown_ms
        self.condition_start_time = None
        self.last_trigger_time = 0
        self.in_cooldown = False
    
    def process(self, features: Dict, timestamp: float) -> Optional[Dict]:
        if not self.enabled:
            return None
        
        condition_met = self._check_condition(features)
        
        # Handle cooldown
        if self.in_cooldown:
            if (timestamp - self.last_trigger_time) * 1000 >= self.cooldown_ms:
                self.in_cooldown = False
            else:
                return None
        
        # Condition met
        if condition_met:
            if self.condition_start_time is None:
                self.condition_start_time = timestamp
            
            hold_duration = (timestamp - self.condition_start_time) * 1000
            
            if hold_duration >= self.hold_time_ms:
                self.last_trigger_time = timestamp
                self.condition_start_time = None
                self.in_cooldown = True
                
                return {
                    'type': 'event',
                    'name': self.name,
                    'triggered': True,
                    'timestamp': timestamp
                }
        else:
            self.condition_start_time = None
        
        return None
    
    def _check_condition(self, features: Dict) -> bool:
        # Your trigger condition
        return features.get('condition_key', False)
```

## Step 2: Update Gesture Imports

Add to `gestures/__init__.py`:
```python
from .your_movement import YourMovement
from .your_state import YourState
from .your_event import YourEvent

__all__ = [
    # ... existing exports
    "YourMovement",
    "YourState",
    "YourEvent"
]
```

## Step 3: Add Feature Extraction (if needed)

If your gesture needs new features not in `HandFeatures` or `HeadFeatures`:

**Option A**: Add to existing extractor (`hand_features.py`):
```python
def extract(self, filtered_landmarks: Optional[Dict]) -> Dict:
    features = self._default_features()
    # ... existing code ...
    
    # Add your new feature
    if left_hand:
        features['your_new_feature'] = self._calculate_your_feature(left_hand)
    
    return features

def _calculate_your_feature(self, landmarks: List) -> float:
    # Your calculation
    return value
```

**Option B**: Create new extractor (`your_features.py`):
```python
class YourFeatures:
    def extract(self, filtered_landmarks: Optional[Dict]) -> Dict:
        features = {'your_feature': 0.0}
        # Extract from landmarks
        return features
```

Then update `FeatureExtractor`:
```python
from .your_features import YourFeatures

class FeatureExtractor:
    def __init__(self):
        self.hand_features = HandFeatures()
        self.head_features = HeadFeatures()
        self.your_features = YourFeatures()  # Add
    
    def extract(self, filtered_landmarks):
        features = self.hand_features.extract(filtered_landmarks)
        features.update(self.head_features.extract(filtered_landmarks))
        features.update(self.your_features.extract(filtered_landmarks))  # Add
        return features
```

## Step 4: Update Config

Add to `config/default_config.yaml`:
```yaml
gestures:
  your_gesture_name:
    enabled: true
    type: "movement"  # or "state" or "event"
    # Add gesture-specific params
    hysteresis_ms: 200  # for states
    hold_time_ms: 100   # for events
    cooldown_ms: 500    # for events
```

## Step 5: Register in GestureTracker

Update `main.py` imports:
```python
from gestures import (
    # ... existing imports
    YourMovement,
    YourState,
    YourEvent
)
```

Update `_initialize_gestures()` method:
```python
def _initialize_gestures(self) -> Dict:
    gestures = {}
    gesture_config = self.config.get('gestures', {})
    
    # Add your gesture
    if gesture_config.get('your_gesture_name', {}).get('enabled', True):
        # For movements
        gestures['your_gesture_name'] = YourMovement()
        
        # For states with params
        params = gesture_config.get('your_gesture_name', {})
        gestures['your_gesture_name'] = YourState(
            hysteresis_ms=params.get('hysteresis_ms', 200)
        )
        
        # For events with params
        params = gesture_config.get('your_gesture_name', {})
        gestures['your_gesture_name'] = YourEvent(
            hold_time_ms=params.get('hold_time_ms', 100),
            cooldown_ms=params.get('cooldown_ms', 500)
        )
    
    return gestures
```

## Step 6: Update Visualizer (optional)

Add to `output/visualizer.py`:
```python
def __init__(self, gesture_tracker, config=None):
    # ... existing code ...
    self.values['your_gesture_name'] = 0.0  # Add to tracked values

def draw_your_panel(self, img, pos):
    # Custom visualization for your gesture
    pass
```

## Quick Reference: Required Feature Keys

Common feature keys available:
- `hand_visible`, `right_hand_visible`, `head_visible` (bool)
- `wrist_x`, `wrist_y`, `wrist_z` (left hand, 0-1)
- `right_wrist_x`, `right_wrist_y`, `right_wrist_z` (0-1)
- `left_pinch_distance`, `right_pinch_distance` (0-1)
- `hands_distance` (0-1)
- `head_x`, `head_y` (0-1)
- `fingers_extended` (0-5)

## Testing Checklist

1. ✅ Gesture class implements `process()` correctly
2. ✅ Returns proper dictionary format
3. ✅ Added to `__init__.py` exports
4. ✅ Config entry added
5. ✅ Registered in `GestureTracker`
6. ✅ Features available (add extraction if needed)
7. ✅ Test with `example_usage.py`