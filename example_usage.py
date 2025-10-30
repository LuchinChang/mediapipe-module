#!/usr/bin/env python3
"""
A simple usage for the tracker and visualizer
"""
from main import GestureTracker
from output.visualizer import SimpleVisualizer


def main():    
    # 1. Create a gesture tracker    
    tracker = GestureTracker()
    
    # 2. Define movement/event/status callbacks
    @tracker.on_movement
    def handle_movement(data):
        print(f"MOVEMENT: {data['name']} = {data['value']}")
    
    @tracker.on_event
    def handle_event(data):
        print(f"EVENT: {data['name']}")
    
    @tracker.on_state
    def handle_state(data):
        print(f"STATE: {data['name']} = {data['value']}")
    
    # 3. Start the tracker
    tracker.start()
    
    # 4. Keep the main thread alive
    try:
        while True:
            # Type q to quit
            if 0xFF in [ord('q'), ord('Q'), 27]:
                break
    finally:
        tracker.stop()

    # Alternatively, use the visualizer to debug and calibrate gestures' thresholds
    # viz = SimpleVisualizer(tracker)
    # viz.run()

if __name__ == "__main__":
    main()