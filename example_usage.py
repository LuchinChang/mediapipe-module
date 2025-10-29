#!/usr/bin/env python3
"""
Example: Concordia-style Musical Instrument
Demonstrates multi-hand, head, and face tracking for immersive sonic exploration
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
            frequency = 200 + value * 600  # 200-800 Hz
            
        elif name == 'left_hand_y':
            amplitude = value
            
        elif name == 'right_hand_x':
            cutoff = value * 10000
            
        elif name == 'right_hand_y':
            resonance = value
            
        elif name == 'left_hand_pinch':
            grain_size = 10 + value * 200
            
        elif name == 'right_hand_pinch':
            effect_mix = value
            
        elif name == 'hand_distance':
            global stereo_width
            stereo_width = value
            
        elif name == 'left_hand_z':
            global reverb_amount
            reverb_amount = value
            
        elif name == 'head_x':
            pan = value * 2 - 1  # -1 to 1
            
        elif name == 'head_y':
            master_param = value
    
    @tracker.on_state
    def select_layer(data):
        """Finger count selects planetary data layer"""
        if data['name'] == 'left_hand_finger_count' and data['changed']:
            nonlocal active_layer
            active_layer = data['value']
            print(f"🪐 Layer: {active_layer}")
    
    @tracker.on_event
    def trigger_event(data):
        """Handle all gesture events"""
        name = data['name']
        
        if name == 'left_hand_fist_close':
            print("⚡ Left fist")
            # trigger_note_on()
            
        elif name == 'right_hand_fist_close':
            print("⚡ Right fist")
            # trigger_note_off()
            
        elif name == 'left_hand_pinch_event':
            print("🤏 Left pinch")
            # trigger_sample()
            
        elif name == 'right_hand_pinch_event':
            print("🤏 Right pinch")
            # set_loop_point()
            
        elif name == 'hands_clap':
            print("👏 Clap")
            # set_beat_marker()
            
        elif name == 'eyebrow_flash':
            print("🤨 Eyebrow")
            # trigger_accent()
            
        elif name == 'mouth_open':
            print("😮 Mouth")
            # trigger_vocal_sample()
    
    print("\nStarting Concordia instrument...")
    print("=" * 60)
    print("CONTINUOUS CONTROLS:")
    print("  🎵 Left hand X/Y: Pitch and amplitude")
    print("  🎛️  Right hand X/Y: Filter and resonance")
    print("  ✊ Left/right pinch: Grain size / Effects")
    print("  🤝 Hand distance: Stereo width")
    print("  👋 Left hand Z: Reverb depth")
    print("  👤 Head X/Y: Pan and global control")
    print("  🖐️  Fingers: Select layer (0-5)")
    print("\nEVENT TRIGGERS:")
    print("  ✊ Left/right fist: Note ON/OFF")
    print("  🤏 Left/right pinch: Sample / Loop point")
    print("  👏 Hands clap: Beat marker")
    print("  👋 Wave: Clear effects")
    print("  😉 Eye winks: Record / Playback")
    print("  🤨 Eyebrow flash: Accent")
    print("  😮 Mouth open: Vocal trigger")
    print("=" * 60)
    print("\nPress Ctrl+C to stop\n")
    
    viz = GestureVisualizer(tracker)
    tracker.start()
    viz.run()

if __name__ == "__main__":

    main()