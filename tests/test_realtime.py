#!/usr/bin/env python3
"""
Real-time Gesture Visualization Test

This script provides a visual window showing:
- Live camera feed with hand tracking
- Detected gestures in real-time
- Hand position and movement data
- Finger count state
- Event triggers (fist close)

Combines the MediaPipe visualization with the gesture module.
"""

import cv2
import numpy as np
import time
import sys
import os
from dataclasses import dataclass

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import GestureTracker


@dataclass
class VisualizationConfig:
    """Configuration for visualization"""
    WINDOW_NAME: str = "Concordia Gesture Tracker - Real-time Visualization"
    CAMERA_WIDTH: int = 1280
    CAMERA_HEIGHT: int = 1280
    FLIP_HORIZONTAL: bool = True
    
    # Colors
    COLOR_GREEN: tuple = (0, 255, 0)
    COLOR_BLUE: tuple = (255, 0, 0)
    COLOR_RED: tuple = (0, 0, 255)
    COLOR_YELLOW: tuple = (0, 255, 255)
    COLOR_WHITE: tuple = (255, 255, 255)
    COLOR_BLACK: tuple = (0, 0, 0)
    COLOR_PURPLE: tuple = (255, 0, 255)
    
    # Text settings
    FONT: int = cv2.FONT_HERSHEY_SIMPLEX
    FONT_SCALE: float = 0.3
    FONT_SCALE_LARGE: float = 1.2
    FONT_THICKNESS: int = 1
    
    # Layout
    PANEL_WIDTH: int = 100
    MARGIN: int = 20
    LINE_HEIGHT: int = 35


class GestureVisualizer:
    """Handles real-time visualization of gesture tracking"""
    
    def __init__(self, config=None):
        self.config = config or VisualizationConfig()
        
        # State tracking
        self.current_movement = 0.0
        self.current_state = 0
        self.last_event_time = 0
        self.event_display_duration = 1.0  # seconds
        self.last_event_name = ""
        
        # History for visualization
        self.movement_history = []
        self.max_history = 100
        
        # Initialize gesture tracker
        print("Initializing gesture tracker...")
        self.tracker = GestureTracker()
        
        # Register callbacks
        self.tracker.on_movement(self._on_movement)
        self.tracker.on_state(self._on_state)
        self.tracker.on_event(self._on_event)
        
        # Start tracking
        self.tracker.start()
        
        # Get camera from tracker's mediapipe manager
        self.camera = self.tracker.mediapipe_manager.camera
        
        print("✅ Gesture tracker initialized")
    
    def _on_movement(self, data):
        """Handle movement updates"""
        if data['name'] == 'left_hand_x':
            self.current_movement = data['value']
            self.movement_history.append(self.current_movement)
            if len(self.movement_history) > self.max_history:
                self.movement_history.pop(0)
    
    def _on_state(self, data):
        """Handle state changes"""
        if data['name'] == 'left_hand_finger_count':
            self.current_state = data['value']
    
    def _on_event(self, data):
        """Handle events"""
        if data.get('triggered'):
            self.last_event_time = time.time()
            self.last_event_name = data['name']
    
    def draw_text_with_background(self, image, text, position, 
                                  font_scale=None, color=None, bg_color=None):
        """Draw text with background rectangle"""
        if font_scale is None:
            font_scale = self.config.FONT_SCALE
        if color is None:
            color = self.config.COLOR_GREEN
        if bg_color is None:
            bg_color = self.config.COLOR_BLACK
        
        x, y = position
        
        # Get text size
        (text_width, text_height), baseline = cv2.getTextSize(
            text, self.config.FONT, font_scale, self.config.FONT_THICKNESS
        )
        
        # Draw background
        cv2.rectangle(
            image,
            (x - 5, y - text_height - 5),
            (x + text_width + 5, y + baseline + 5),
            bg_color,
            -1
        )
        
        # Draw text
        cv2.putText(
            image, text, (x, y),
            self.config.FONT, font_scale,
            color, self.config.FONT_THICKNESS
        )
        
        return y + text_height + baseline + 10
    
    def draw_progress_bar(self, image, value, position, width=300, height=30,
                         label="", color=None):
        """Draw a progress bar"""
        if color is None:
            color = self.config.COLOR_BLUE
        
        x, y = position
        
        # Draw label
        if label:
            self.draw_text_with_background(image, label, (x, y - 10))
        
        # Draw background
        cv2.rectangle(image, (x, y), (x + width, y + height), 
                     self.config.COLOR_WHITE, 2)
        
        # Draw filled portion
        fill_width = int(width * value)
        if fill_width > 0:
            cv2.rectangle(image, (x + 2, y + 2), 
                         (x + fill_width - 2, y + height - 2),
                         color, -1)
        
        # Draw value text
        value_text = f"{value:.2f}"
        cv2.putText(image, value_text, (x + width + 10, y + 20),
                   self.config.FONT, 0.5, self.config.COLOR_WHITE, 1)
        
        return y + height + 20
    
    def draw_finger_indicator(self, image, finger_count, position):
        """Draw visual indicator for finger count"""
        x, y = position
        
        # Draw label
        y = self.draw_text_with_background(
            image, "Finger Count:", (x, y),
            color=self.config.COLOR_YELLOW
        )
        
        # Draw fingers
        finger_size = 40
        finger_spacing = 50
        
        for i in range(5):
            finger_x = x + i * finger_spacing
            finger_y = y + 10
            
            # Draw finger shape
            if i < finger_count:
                # Extended finger
                color = self.config.COLOR_GREEN
                cv2.rectangle(image, 
                            (finger_x, finger_y),
                            (finger_x + 35, finger_y + finger_size),
                            color, -1)
                # Fingertip
                cv2.circle(image, (finger_x + 17, finger_y), 12, color, -1)
            else:
                # Retracted finger
                color = self.config.COLOR_RED
                cv2.rectangle(image, 
                            (finger_x, finger_y + 20),
                            (finger_x + 35, finger_y + finger_size),
                            color, -1)
        
        # Draw count number
        count_text = f"{finger_count}"
        cv2.putText(image, count_text, 
                   (x + 260, y + 40),
                   self.config.FONT, 1.5,
                   self.config.COLOR_WHITE, 3)
        
        return y + finger_size + 30
    
    def draw_movement_graph(self, image, position, width=300, height=80):
        """Draw movement history graph"""
        x, y = position
        
        # Draw label
        y = self.draw_text_with_background(
            image, "Movement History:", (x, y - 10),
            color=self.config.COLOR_BLUE
        )
        
        # Draw graph background
        cv2.rectangle(image, (x, y), (x + width, y + height),
                     self.config.COLOR_WHITE, 1)
        
        # Draw history
        if len(self.movement_history) > 1:
            points = []
            for i, value in enumerate(self.movement_history):
                px = x + int((i / self.max_history) * width)
                py = y + height - int(value * height)
                points.append((px, py))
            
            # Draw lines
            for i in range(len(points) - 1):
                cv2.line(image, points[i], points[i + 1],
                        self.config.COLOR_BLUE, 2)
        
        return y + height + 20
    
    def draw_event_indicator(self, image, position):
        """Draw event trigger indicator"""
        x, y = position
        
        # Check if event was recent
        time_since_event = time.time() - self.last_event_time
        
        if time_since_event < self.event_display_duration:
            # Calculate fade
            fade = 1.0 - (time_since_event / self.event_display_duration)
            
            # Draw pulsing box
            pulse_size = int(20 * fade)
            color = self.config.COLOR_RED
            
            cv2.rectangle(image,
                         (x - pulse_size, y - pulse_size),
                         (x + 350 + pulse_size, y + 80 + pulse_size),
                         color, 3)
            
            # Draw text
            self.draw_text_with_background(
                image, "🎯 EVENT TRIGGERED! 🎯",
                (x + 20, y + 30),
                font_scale=self.config.FONT_SCALE_LARGE,
                color=self.config.COLOR_RED
            )
            
            self.draw_text_with_background(
                image, "Fist Close Detected",
                (x + 50, y + 60),
                color=self.config.COLOR_YELLOW
            )
        else:
            # Draw inactive state
            self.draw_text_with_background(
                image, "Event: Waiting for fist close...",
                (x, y),
                color=self.config.COLOR_WHITE
            )
        
        return y + 100
    
    def draw_info_panel(self, image):
        """Draw complete information panel"""
        panel_x = self.config.MARGIN
        panel_y = self.config.MARGIN
        
        # Title
        panel_y = self.draw_text_with_background(
            image, "Concordia Gesture Tracker",
            (panel_x, panel_y),
            font_scale=self.config.FONT_SCALE_LARGE,
            color=self.config.COLOR_YELLOW
        )
        
        panel_y += 10
        
        # Movement section
        panel_y = self.draw_text_with_background(
            image, "=== MOVEMENT (Left Hand X) ===",
            (panel_x, panel_y),
            color=self.config.COLOR_BLUE
        )
        
        panel_y = self.draw_progress_bar(
            image, self.current_movement,
            (panel_x, panel_y),
            label=""
        )
        
        panel_y = self.draw_movement_graph(
            image, (panel_x, panel_y)
        )
        
        panel_y += 10
        
        # State section
        panel_y = self.draw_text_with_background(
            image, "=== STATE (Finger Count) ===",
            (panel_x, panel_y),
            color=self.config.COLOR_YELLOW
        )
        
        panel_y = self.draw_finger_indicator(
            image, self.current_state,
            (panel_x, panel_y)
        )
        
        panel_y += 10
        
        # Event section
        panel_y = self.draw_text_with_background(
            image, "=== EVENT (Fist Close) ===",
            (panel_x, panel_y),
            color=self.config.COLOR_RED
        )
        
        panel_y = self.draw_event_indicator(
            image, (panel_x, panel_y)
        )
        
    def run(self):
        """Main visualization loop"""
        print("\n" + "=" * 60)
        print("Concordia Gesture Tracker - Real-time Visualization")
        print("=" * 60)
        print("\nShow your LEFT HAND to the camera")
        print("\nControls:")
        print("  Q - Quit")
        print("  R - Reset movement history")
        print("\nGestures being tracked:")
        print("  1. Movement: Left hand X position (horizontal)")
        print("  2. State: Number of extended fingers (0-5)")
        print("  3. Event: Fist close trigger")
        print("=" * 60)
        print()
        
        try:
            while True:
                # Read frame from camera
                success, frame = self.camera.read_frame()
                
                if not success or frame is None:
                    print("Failed to capture frame")
                    time.sleep(0.1)
                    continue
                
                # Convert RGB to BGR for OpenCV display
                frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
                
                # Flip horizontally for selfie view
                if self.config.FLIP_HORIZONTAL:
                    frame_bgr = cv2.flip(frame_bgr, 1)
                
                # Create dark overlay for info panel area
                overlay = frame_bgr.copy()
                cv2.rectangle(overlay, (0, 0), 
                            (self.config.PANEL_WIDTH + 50, frame_bgr.shape[0]),
                            (0, 0, 0), -1)
                frame_bgr = cv2.addWeighted(overlay, 0.6, frame_bgr, 0.4, 0)
                
                # Draw info panel
                self.draw_info_panel(frame_bgr)
                
                # Draw FPS
                fps_text = "FPS: ~30"
                cv2.putText(frame_bgr, fps_text,
                           (frame_bgr.shape[1] - 150, 30),
                           self.config.FONT, 0.7,
                           self.config.COLOR_GREEN, 2)
                
                # Show frame
                cv2.imshow(self.config.WINDOW_NAME, frame_bgr)
                
                # Handle keyboard input
                key = cv2.waitKey(1) & 0xFF
                
                if key == ord('q') or key == ord('Q'):
                    print("\nQuitting...")
                    break
                elif key == ord('r') or key == ord('R'):
                    print("Resetting movement history...")
                    self.movement_history = []
                elif key == 27:  # ESC
                    break
                
        except KeyboardInterrupt:
            print("\n\nInterrupted by user")
        
        finally:
            # Cleanup
            print("Cleaning up...")
            self.tracker.stop()
            cv2.destroyAllWindows()
            print("✅ Visualization stopped")


def main():
    """Main entry point"""
    try:
        visualizer = GestureVisualizer()
        visualizer.run()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()