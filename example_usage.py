#!/usr/bin/env python3
"""
Example: Concordia-style Musical Instrument
Demonstrates multi-hand and head tracking for immersive sonic exploration
"""
import time
from main import GestureTracker
from output.visualizer import GestureVisualizer

def main():
    """Concordia instrument example"""
    
    print("Initializing Concordia gesture instrument...")
    tracker = GestureTracker()
    
    # Instrument state
    active_layer = 0
    reverb_amount = 0.0
    stereo_width = 0.5
    
    @tracker.on_movement
    def control_parameters(data):
        """Map gestures to sonic parameters"""
        name = data['name']
        value = data['value']
        
        if name == 'left_hand_x':
            # Melodic/pitch control
            frequency = 200 + value * 600  # 200-800 Hz
            # send_to_synth('pitch', frequency)
            
        elif name == 'left_hand_y':
            # Volume/amplitude
            amplitude = value
            # send_to_synth('amplitude', amplitude)
            
        elif name == 'right_hand_x':
            # Filter cutoff
            cutoff = value * 10000
            # send_to_synth('cutoff', cutoff)
            
        elif name == 'right_hand_y':
            # Resonance/timbre
            resonance = value
            # send_to_synth('resonance', resonance)
            
        elif name == 'left_hand_pinch':
            # Grain size or granular density
            grain_size = 10 + value * 200
            # send_to_synth('grain_size', grain_size)
            
        elif name == 'right_hand_pinch':
            # Effect intensity
            effect_mix = value
            # send_to_synth('effect_mix', effect_mix)
            
        elif name == 'hand_distance':
            global stereo_width
            stereo_width = value
            # send_to_synth('stereo_width', value)
            
        elif name == 'left_hand_z':
            global reverb_amount
            reverb_amount = value
            # send_to_synth('reverb', value)
            
        elif name == 'head_x':
            # Pan or scene selection
            pan = value * 2 - 1  # -1 to 1
            # send_to_synth('pan', pan)
            
        elif name == 'head_y':
            # Global parameter (master filter, tempo)
            master_param = value
            # send_to_synth('master', master_param)
    
    @tracker.on_state
    def select_layer(data):
        """Finger count selects planetary data layer"""
        if data['name'] == 'left_hand_finger_count' and data['changed']:
            global active_layer
            active_layer = data['value']
            layer_names = ['Sun', 'Mercury', 'Venus', 'Earth', 'Mars', 'Jupiter']
            print(f"\n🪐 Layer: {layer_names[active_layer] if active_layer < 6 else 'Custom'}")
    
    @tracker.on_event
    def trigger_event(data):
        """Fist triggers note/event"""
        if data['name'] == 'left_hand_fist_close' and data['triggered']:
            print(f"\n⚡ Event triggered!")
            # trigger_note() or trigger_sample()
    
    print("\nStarting Concordia instrument...")
    print("🎵 Left hand X/Y: Pitch and amplitude")
    print("🎛️  Right hand X/Y: Filter and resonance")
    print("✊ Left pinch: Grain size | Right pinch: Effects")
    print("🤝 Hand distance: Stereo width")
    print("👋 Left hand Z: Reverb depth")
    print("👤 Head X/Y: Pan and global control")
    print("🖐️  Fingers: Select layer (0-5)")
    print("\nPress Ctrl+C to stop\n")
    
    viz = GestureVisualizer(tracker)
    tracker.start()
    viz.run()
    
    try:
        while True:
            # Poll values for display
            # Left hand
            left_x = tracker.get_movement('left_hand_x')
            left_y = tracker.get_movement('left_hand_y')
            left_z = tracker.get_movement('left_hand_z')
            left_pinch = tracker.get_movement('left_hand_pinch')
            
            # Right hand
            right_x = tracker.get_movement('right_hand_x')
            right_y = tracker.get_movement('right_hand_y')
            right_z = tracker.get_movement('right_hand_z')
            right_pinch = tracker.get_movement('right_hand_pinch')
            
            # Head
            head_x = tracker.get_movement('head_x')
            head_y = tracker.get_movement('head_y')
            
            # Both hands
            hand_dist = tracker.get_movement('hand_distance')
            
            # State
            layer = tracker.get_state('left_hand_finger_count')
            
            # Multi-line debug output
            print("\033[2J\033[H")  # Clear screen
            print("=" * 60)
            print(f"Layer: {layer}")
            print("=" * 60)
            print(f"LEFT HAND:   X: {left_x:.2f}  Y: {left_y:.2f}  Z: {left_z:.2f}  Pinch: {left_pinch:.2f}")
            print(f"RIGHT HAND:  X: {right_x:.2f}  Y: {right_y:.2f}  Z: {right_z:.2f}  Pinch: {right_pinch:.2f}")
            print(f"HEAD:        X: {head_x:.2f}  Y: {head_y:.2f}")
            print(f"DISTANCE:    {hand_dist:.2f}")
            print(f"SPATIAL:     Reverb: {reverb_amount:.2f}  Stereo: {stereo_width:.2f}")
            print("=" * 60)
            
            time.sleep(0.033)
            
    except KeyboardInterrupt:
        print("\n\nStopping...")
        tracker.stop()
        print("Done!")

if __name__ == "__main__":
    main()