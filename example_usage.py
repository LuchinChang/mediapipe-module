#!/usr/bin/env python3
"""
Example: Using GestureTracker in your application

This script demonstrates how to integrate the gesture tracker
into your own application.
"""

import time
from main import GestureTracker
from output.visualizer import GestureVisualizer


def main():
    """Example application using gesture tracking"""
    
    # Initialize tracker
    print("Initializing gesture tracker...")
    tracker = GestureTracker()
    
    # Example: Music application state
    current_note = 60  # MIDI note number
    current_preset = 0
    synth_active = False
    
    # Register gesture callbacks
    @tracker.on_movement
    def control_frequency(data):
        """Map hand position to frequency/pitch"""
        if data['name'] == 'left_hand_x':
            # Map 0-1 to MIDI note range (e.g., 48-84)
            midi_note = int(48 + data['value'] * 36)
            # Convert to frequency
            frequency = 440.0 * (2.0 ** ((midi_note - 69) / 12.0))
            
            # Here you would send this to your synthesizer
            # For demo, just print occasionally
            pass
    
    @tracker.on_state
    def select_preset(data):
        """Use finger count to select presets/layers"""
        if data['name'] == 'left_hand_finger_count' and data['changed']:
            global current_preset
            current_preset = data['value']
            print(f"\n🎹 Preset changed to: {current_preset}")
            
            # Here you would load preset {current_preset}
            # load_synth_preset(current_preset)
    
    @tracker.on_event
    def trigger_action(data):
        """Use fist close to trigger events"""
        if data['name'] == 'left_hand_fist_close' and data['triggered']:
            nonlocal synth_active
            synth_active = not synth_active
            status = "ON" if synth_active else "OFF"
            print(f"\n🔊 Synth toggled: {status}")
            
            # Here you would start/stop your synthesizer
            # if synth_active:
            #     synth.note_on(current_note)
            # else:
            #     synth.note_off(current_note)
    
    # Start tracking
    print("\nStarting gesture tracking...")
    print("Move your left hand to control the synth!")
    print("Press Ctrl+C to stop\n")
    
    viz = GestureVisualizer(tracker)
    
    tracker.start()
    viz.run()
    
    try:
        # Main application loop
        while True:
            # Poll current values when needed
            hand_x = tracker.get_movement('left_hand_x')
            finger_count = tracker.get_state('left_hand_finger_count')
            
            # Your application logic here
            # For example, update synthesizer parameters
            # synth.set_cutoff(hand_x * 10000)  # Filter cutoff
            
            # Update display
            print(f"\rPreset: {finger_count} | Hand X: {hand_x:.2f} | Synth: {'ON ' if synth_active else 'OFF'}", 
                  end='', flush=True)
            
            time.sleep(0.033)  # ~30 fps
            
    except KeyboardInterrupt:
        print("\n\nStopping...")
        tracker.stop()
        print("Done!")


if __name__ == "__main__":
    main()
