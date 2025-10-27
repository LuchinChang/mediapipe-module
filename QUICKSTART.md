# MediaPipe Gesture Module - Quick Start Guide

## 🚀 Getting Started in 5 Minutes

### Step 1: Install Dependencies

```bash
cd mediapipe_gesture_module
pip install -r requirements.txt
```

### Step 2: Run the Test

```bash
python tests/test_basic.py
```

You should see:
```
Initializing GestureTracker...
Starting gesture recognition...

Instructions:
1. Move your LEFT HAND left/right (tests movement)
2. Extend different numbers of fingers (tests state)
3. Close fist quickly (tests event)

📍 X: [────────────●────────────] 0.54  |  ✋ Fingers: 👆👆     (2)
```

### Step 3: Try the Example

```bash
python example_usage.py
```

### Step 4: Use in Your Code

```python
from mediapipe_gesture_module import GestureTracker

# Initialize
tracker = GestureTracker()

# Method 1: Callbacks (recommended for events)
@tracker.on_movement
def on_move(data):
    print(f"Hand X: {data['value']}")

@tracker.on_state
def on_state_change(data):
    if data['changed']:
        print(f"Fingers: {data['value']}")

@tracker.on_event
def on_fist_close(data):
    if data['triggered']:
        print("Fist closed!")

# Start tracking
tracker.start()

# Keep your program running
try:
    while True:
        # Your code here
        pass
except KeyboardInterrupt:
    tracker.stop()
```

```python
# Method 2: Polling (recommended for continuous control)
tracker.start()

while True:
    # Get current values
    x = tracker.get_movement('left_hand_x')
    fingers = tracker.get_state('left_hand_finger_count')
    
    # Use in your application
    synth.set_frequency(x * 1000)
    synth.set_preset(fingers)
```

## 📁 File Structure

```
mediapipe_gesture_module/
├── README.md                    ← Full documentation
├── IMPLEMENTATION_SUMMARY.md    ← Technical details
├── requirements.txt             ← Dependencies
├── example_usage.py             ← Usage example
├── main.py                      ← Main GestureTracker class
├── config/
│   └── default_config.yaml      ← Configuration
├── tests/
│   └── test_basic.py            ← Test script
└── [core, filtering, features, gestures, output]/
    └── ...                      ← Implementation modules
```

## 🎯 Three Gestures Available

1. **left_hand_x** (Movement)
   - Horizontal position (0-1)
   - Smooth, continuous tracking
   - Use for: pitch, pan, frequency

2. **left_hand_finger_count** (State)
   - Number of extended fingers (0-5)
   - State changes with hysteresis
   - Use for: preset selection, mode switching

3. **left_hand_fist_close** (Event)
   - Triggers when fist closes
   - Has cooldown to prevent re-triggering
   - Use for: note on/off, triggers, bangs

## ⚙️ Configuration

Edit `config/default_config.yaml` to adjust:
- Camera settings
- Filter smoothness (min_cutoff)
- Filter responsiveness (beta)
- Gesture timing (hysteresis, hold times, cooldowns)

## 🔧 Troubleshooting

**Camera not found?**
- Change `device_id` in config (try 0, 1, 2...)
- Check camera permissions

**Tracking not working?**
- Use LEFT hand only
- Ensure good lighting
- Keep hand visible in frame

**Too jittery?**
- Increase `min_cutoff` in config (more smoothing)

**Too laggy?**
- Decrease `min_cutoff` in config (less smoothing)

## 📖 More Information

- **Full documentation**: See `README.md`
- **Architecture details**: See `IMPLEMENTATION_SUMMARY.md`
- **Example usage**: Run `example_usage.py`

## 🎵 Integration with Concordia

This gesture module is designed to integrate with the Concordia project for controlling:
- Planetary sonification parameters
- OSC message generation for Ableton Live
- Spatial audio positioning
- Visual parameter control

The module outputs can be easily mapped to OSC messages for integration with existing Concordia prototypes.

## 🚧 Next Steps

1. Test with your hardware
2. Customize configuration for your use case
3. Add new gestures by extending the architecture
4. Integrate with your audio/visual application

## 💡 Tips

- Use **callbacks** for discrete events (fist close, state changes)
- Use **polling** for continuous parameters (hand position)
- Combine multiple gestures for complex interactions
- The system runs at ~30 FPS with low CPU usage
- All coordinates are normalized (0-1) for easy scaling

## 🎉 You're Ready!

The gesture recognition system is complete and ready to use. Start with the test script to see it in action, then integrate into your application using the example as a guide.

Happy gesturing! 👋
