# MediaPipe Gesture Recognition Module

A complete gesture recognition pipeline implementing Movement, State, and Event gestures using MediaPipe Hands tracking with One Euro Filter smoothing.

## Overview

This module implements a layered architecture for real-time hand gesture recognition:

```
Application Layer (User Code)
       ↓
Output Manager (Event Dispatcher)
       ↓
Gesture Recognition Layer
  - Movement Processor
  - State Detector
  - Event Detector
       ↓
Feature Extraction Layer
       ↓
Filtering/Smoothing Layer
       ↓
MediaPipe Interface Layer
       ↓
Camera Hardware
```

## Three Core Gestures

### 1. MOVEMENT: Left Hand X Position
- **Type**: Continuous tracking
- **Output**: Float value (0-1) updated every frame
- **Filtering**: One Euro Filter for smooth tracking
- **Use case**: Control pitch, frequency, or any horizontal parameter

### 2. STATE: Left Hand Finger Count
- **Type**: Discrete state (0-5 fingers)
- **Hysteresis**: 200ms stability required before state change
- **Output**: Integer state with change detection
- **Use case**: Select presets, layers, modes, or scales

### 3. EVENT: Left Hand Fist Close
- **Type**: Discrete trigger
- **State Machine**: OPEN → CLOSING → CLOSED → TRIGGER → COOLDOWN
- **Hold time**: 100ms in closed state before triggering
- **Cooldown**: 500ms after trigger
- **Use case**: Trigger notes, start sequences, bang messages

## Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Or install individually
pip install mediapipe>=0.10.0 opencv-python>=4.8.0 numpy>=1.24.0 pyyaml>=6.0
```

## Quick Start

```python
from mediapipe_gesture_module import GestureTracker

# Initialize tracker
tracker = GestureTracker()

# Register callbacks
@tracker.on_movement
def handle_movement(data):
    print(f"Hand X: {data['value']:.3f}")

@tracker.on_state
def handle_state(data):
    if data['changed']:
        print(f"Fingers: {data['value']}")

@tracker.on_event
def handle_event(data):
    if data['triggered']:
        print("Fist closed!")

# Start tracking
tracker.start()

# Or poll current values
while True:
    x_pos = tracker.get_movement('left_hand_x')
    fingers = tracker.get_state('left_hand_finger_count')
    # ... your code here ...

# Stop when done
tracker.stop()
```

## Running the Test

```bash
cd mediapipe_gesture_module
python tests/test_basic.py
```

Expected output:
```
Initializing GestureTracker...
Starting gesture recognition...

Instructions:
1. Move your LEFT HAND left/right (tests movement)
2. Extend different numbers of fingers (tests state)
3. Close fist quickly (tests event)

📍 X: [────────────●────────────] 0.54  |  ✋ Fingers: 👆👆     (2)

✋ STATE: left_hand_finger_count changed from 2 to 5
🎯 EVENT: left_hand_fist_close TRIGGERED!
```

## Architecture Details

### Core Components

#### 1. MediaPipe Interface (`core/mediapipe_interface.py`)
- Wraps MediaPipe Hands API
- Manages camera input
- Extracts 21 hand landmarks
- Handles tracking loss gracefully

#### 2. Filtering Layer (`filtering/`)
- **One Euro Filter**: Speed-adaptive smoothing
  - Fast movements = less smoothing (responsive)
  - Slow movements = more smoothing (reduces jitter)
- **Filter Manager**: Orchestrates 63 filters (21 landmarks × 3 coordinates)

#### 3. Feature Extraction (`features/`)
- Converts raw landmarks to meaningful features
- Finger extension detection using landmark geometry
- Hand visibility tracking

#### 4. Gesture Recognition (`gestures/`)
- **Movement Processor**: Continuous value tracking
- **State Detector**: Discrete state with hysteresis
- **Event Detector**: State machine for event triggering

#### 5. Output Manager (`output/`)
- Event dispatching to callbacks
- Latest value caching
- Callback error handling

## Configuration

Edit `config/default_config.yaml`:

```yaml
camera:
  device_id: 0
  width: 640
  height: 480
  fps: 30

filtering:
  enabled: true
  one_euro:
    min_cutoff: 1.0  # Lower = more smoothing
    beta: 0.007      # Higher = more reactive to speed
    d_cutoff: 1.0

gestures:
  left_hand_finger_count:
    hysteresis_ms: 200  # State change delay
  
  left_hand_fist_close:
    hold_time_ms: 100   # Hold time before trigger
    cooldown_ms: 500    # Cooldown after trigger
```

## File Structure

```
mediapipe_gesture_module/
├── __init__.py
├── main.py                    # GestureTracker main class
├── config/
│   └── default_config.yaml
├── core/
│   ├── mediapipe_interface.py # MediaPipe wrapper
│   └── camera_input.py        # Camera management
├── filtering/
│   ├── one_euro_filter.py     # One Euro Filter
│   └── filter_manager.py      # Filter orchestration
├── features/
│   ├── feature_extractor.py   # Main coordinator
│   └── hand_features.py       # Hand calculations
├── gestures/
│   ├── base_gesture.py        # Base class
│   ├── movement_processor.py  # Left Hand X
│   ├── state_detector.py      # Finger count
│   └── event_detector.py      # Fist close
├── output/
│   ├── output_manager.py      # Event dispatcher
│   └── callback_registry.py   # Callback management
├── tests/
│   └── test_basic.py          # Integration test
├── requirements.txt
└── README.md
```

## Success Criteria

The pipeline is working correctly when:

### Movement
- ✅ Moving left hand horizontally produces smooth continuous values (0-1)
- ✅ Values update at ~30 FPS
- ✅ One Euro Filter reduces jitter without noticeable lag
- ✅ Values return to baseline when hand is centered

### State
- ✅ Extending 0-5 fingers produces correct state values
- ✅ State changes don't flicker (hysteresis working)
- ✅ State persists when hand is held steady
- ✅ Callbacks fire only on actual changes

### Event
- ✅ Closing fist from open hand triggers event
- ✅ Event doesn't re-trigger until cooldown completes
- ✅ Partial closures don't trigger event
- ✅ Event timing is responsive (<200ms from close to trigger)

### System
- ✅ No crashes when hand leaves frame
- ✅ Camera initializes successfully
- ✅ All callbacks execute without errors
- ✅ CPU usage is reasonable (<30% on modern laptop)
- ✅ Frame rate stays consistent at ~30 FPS

## Extending the System

To add new gestures:

1. Create a new gesture class inheriting from `BaseGesture`
2. Implement the `process()` method
3. Add configuration in `config/default_config.yaml`
4. Register in `GestureTracker.__init__()`

Example:
```python
from gestures.base_gesture import BaseGesture

class MyCustomGesture(BaseGesture):
    def __init__(self):
        super().__init__("my_gesture", "movement")
    
    def process(self, features, timestamp):
        # Your logic here
        return {
            'type': 'movement',
            'name': self.name,
            'value': some_value,
            'timestamp': timestamp
        }
```

## Troubleshooting

### Camera not found
- Check device_id in config (try 0, 1, 2...)
- Ensure webcam is connected and not in use
- Check camera permissions

### Tracking issues
- Ensure good lighting
- Keep hand within camera frame
- Show left hand (right hand is ignored)
- Adjust min_detection_confidence in config

### Jittery output
- Increase min_cutoff in One Euro Filter
- Increase hysteresis_ms for states

### Lag/slow response
- Decrease min_cutoff in One Euro Filter
- Reduce camera resolution in config

## License

This implementation is part of the Concordia project for Fall 2025.

## References

- MediaPipe Hands: https://google.github.io/mediapipe/solutions/hands.html
- One Euro Filter Paper: Casiez, G., Roussel, N. and Vogel, D. (2012) 1€ Filter: A Simple Speed-based Low-pass Filter
