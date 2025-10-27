"""
Basic integration test for the gesture pipeline

This script demonstrates how to use the GestureTracker and validates
that all three core gestures (Movement, State, Event) are working correctly.
"""

import time
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import GestureTracker


def test_pipeline():
    """Test the complete gesture recognition pipeline"""
    
    print("Initializing GestureTracker...")
    try:
        tracker = GestureTracker()
    except Exception as e:
        print(f"Error initializing tracker: {e}")
        print("\nMake sure you have a webcam connected and the required packages installed:")
        print("  pip install mediapipe opencv-python numpy pyyaml")
        return
    
    # Register callbacks
    print("\nRegistering callbacks...")
    
    @tracker.on_movement
    def handle_movement(data):
        """Handle movement gesture updates"""
        # Only print occasionally to avoid flooding console
        pass  # Movement printing handled in main loop
    
    @tracker.on_event
    def handle_event(data):
        """Handle event gesture triggers"""
        if data.get('triggered'):
            print(f"\n🎯 EVENT: {data['name']} TRIGGERED!")
    
    @tracker.on_state
    def handle_state(data):
        """Handle state gesture changes"""
        if data['changed']:
            print(f"\n✋ STATE: {data['name']} changed from "
                  f"{data['previous_value']} to {data['value']}")
    
    # Start tracking
    print("\n" + "="*60)
    print("Starting gesture recognition...")
    print("="*60)
    print("\nInstructions:")
    print("1. Move your LEFT HAND left/right (tests movement)")
    print("2. Extend different numbers of fingers (tests state)")
    print("3. Close fist quickly (tests event)")
    print("\n   💡 Tip: Make sure your left hand is visible to the camera")
    print("\nPress Ctrl+C to stop\n")
    
    tracker.start()
    
    try:
        # Main loop - poll and display current values
        frame_count = 0
        while True:
            # Get current values
            x_pos = tracker.get_movement('left_hand_x')
            finger_count = tracker.get_state('left_hand_finger_count')
            
            # Print status every few frames
            if frame_count % 3 == 0:  # Update display ~10 times per second
                # Create visual progress bar for X position
                bar_length = 40
                bar_pos = int(x_pos * bar_length)
                bar = '─' * bar_pos + '●' + '─' * (bar_length - bar_pos - 1)
                
                # Format finger count as visual representation
                finger_visual = '👆' * finger_count + '  ' * (5 - finger_count)
                
                print(f"\r📍 X: [{bar}] {x_pos:.2f}  |  ✋ Fingers: {finger_visual} ({finger_count}) ", 
                      end='', flush=True)
            
            frame_count += 1
            time.sleep(0.033)  # ~30 fps
            
    except KeyboardInterrupt:
        print("\n\n" + "="*60)
        print("Stopping...")
        print("="*60)
        tracker.stop()
        print("\n✅ Test completed successfully!")
        print("\nThe pipeline is working if you saw:")
        print("  ✓ X position updating smoothly as you moved your hand")
        print("  ✓ Finger count changing as you extended/retracted fingers")
        print("  ✓ Event triggering when you closed your fist")


if __name__ == "__main__":
    test_pipeline()
