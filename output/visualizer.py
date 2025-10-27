"""
Real-time visualization for gesture tracking
"""

import cv2
import numpy as np
import time
from dataclasses import dataclass, field
from typing import Dict


@dataclass
class VisualizationConfig:
    """Configuration for visualization"""
    WINDOW_NAME: str = "Concordia Gesture Tracker"
    FLIP_HORIZONTAL: bool = True
    
    # Colors
    COLOR_GREEN: tuple = (0, 255, 0)
    COLOR_BLUE: tuple = (255, 0, 0)
    COLOR_RED: tuple = (0, 0, 255)
    COLOR_YELLOW: tuple = (0, 255, 255)
    COLOR_CYAN: tuple = (255, 255, 0)
    COLOR_MAGENTA: tuple = (255, 0, 255)
    COLOR_WHITE: tuple = (255, 255, 255)
    COLOR_BLACK: tuple = (0, 0, 0)
    
    FONT: int = cv2.FONT_HERSHEY_SIMPLEX
    FONT_SCALE: float = 0.4
    FONT_SCALE_LARGE: float = 0.7
    FONT_THICKNESS: int = 1
    MARGIN: int = 10


class GestureVisualizer:
    """Real-time visualization of all gesture tracking"""
    
    def __init__(self, gesture_tracker, config=None):
        self.config = config or VisualizationConfig()
        self.tracker = gesture_tracker
        
        # Track all gesture values
        self.values: Dict[str, float] = {
            'left_hand_x': 0.0, 'left_hand_y': 0.0, 'left_hand_z': 0.0,
            'right_hand_x': 0.0, 'right_hand_y': 0.0, 'right_hand_z': 0.0,
            'left_hand_pinch': 0.0, 'right_hand_pinch': 0.0,
            'hand_distance': 0.0, 'head_x': 0.5, 'head_y': 0.5,
            'left_hand_finger_count': 0
        }
        
        self.last_event_time = 0
        self.event_display_duration = 0.5
        
        # Register callbacks
        self.tracker.on_movement(self._on_movement)
        self.tracker.on_state(self._on_state)
        self.tracker.on_event(self._on_event)
        
        self.camera = self.tracker.mediapipe_manager.camera
        print("✅ Visualizer initialized")
    
    def _on_movement(self, data):
        self.values[data['name']] = data['value']
    
    def _on_state(self, data):
        self.values[data['name']] = data['value']
    
    def _on_event(self, data):
        if data.get('triggered'):
            self.last_event_time = time.time()
    
    def draw_text_bg(self, img, text, pos, scale=None, color=None):
        """Draw text with background"""
        scale = scale or self.config.FONT_SCALE
        color = color or self.config.COLOR_WHITE
        x, y = pos
        
        (w, h), baseline = cv2.getTextSize(
            text, self.config.FONT, scale, self.config.FONT_THICKNESS
        )
        
        cv2.rectangle(img, (x-2, y-h-2), (x+w+2, y+baseline+2),
                     self.config.COLOR_BLACK, -1)
        cv2.putText(img, text, (x, y), self.config.FONT, scale,
                   color, self.config.FONT_THICKNESS)
        return y + h + baseline + 8
    
    def draw_bar(self, img, value, pos, width=200, height=20, 
                 label="", color=None):
        """Draw horizontal progress bar"""
        color = color or self.config.COLOR_BLUE
        x, y = pos
        
        if label:
            y = self.draw_text_bg(img, label, (x, y-5), 
                                 scale=self.config.FONT_SCALE)
        
        # Border
        cv2.rectangle(img, (x, y), (x+width, y+height),
                     self.config.COLOR_WHITE, 1)
        
        # Fill
        fill = int(width * value)
        if fill > 0:
            cv2.rectangle(img, (x+1, y+1), (x+fill-1, y+height-1),
                         color, -1)
        
        # Value text
        cv2.putText(img, f"{value:.2f}", (x+width+5, y+15),
                   self.config.FONT, 0.35, self.config.COLOR_WHITE, 1)
        
        return y + height + 10
    
    def draw_hand_panel(self, img, pos, hand='left'):
        """Draw hand controls panel"""
        x, y = pos
        prefix = f"{hand}_hand"
        color = self.config.COLOR_GREEN if hand == 'left' else self.config.COLOR_CYAN
        
        # Title
        y = self.draw_text_bg(img, f"{hand.upper()} HAND", (x, y),
                             scale=self.config.FONT_SCALE_LARGE, color=color)
        
        # X, Y, Z, Pinch
        y = self.draw_bar(img, self.values[f'{prefix}_x'], (x, y),
                         label="X (horiz):", color=color)
        y = self.draw_bar(img, self.values[f'{prefix}_y'], (x, y),
                         label="Y (vert):", color=color)
        y = self.draw_bar(img, self.values[f'{prefix}_z'], (x, y),
                         label="Z (depth):", color=color)
        y = self.draw_bar(img, self.values[f'{prefix}_pinch'], (x, y),
                         label="Pinch:", color=color)
        
        return y + 5
    
    def draw_head_panel(self, img, pos):
        """Draw head tracking panel"""
        x, y = pos
        
        y = self.draw_text_bg(img, "HEAD", (x, y),
                             scale=self.config.FONT_SCALE_LARGE,
                             color=self.config.COLOR_YELLOW)
        
        y = self.draw_bar(img, self.values['head_x'], (x, y),
                         label="X (lateral):", color=self.config.COLOR_YELLOW)
        y = self.draw_bar(img, self.values['head_y'], (x, y),
                         label="Y (vertical):", color=self.config.COLOR_YELLOW)
        
        return y + 5
    
    def draw_spatial_panel(self, img, pos):
        """Draw spatial relationships"""
        x, y = pos
        
        y = self.draw_text_bg(img, "SPATIAL", (x, y),
                             scale=self.config.FONT_SCALE_LARGE,
                             color=self.config.COLOR_MAGENTA)
        
        y = self.draw_bar(img, self.values['hand_distance'], (x, y),
                         label="Hand Dist:", color=self.config.COLOR_MAGENTA)
        
        return y + 5
    
    def draw_state_panel(self, img, pos):
        """Draw state gestures"""
        x, y = pos
        count = int(self.values['left_hand_finger_count'])
        
        y = self.draw_text_bg(img, "STATE", (x, y),
                             scale=self.config.FONT_SCALE_LARGE,
                             color=self.config.COLOR_BLUE)
        
        # Finger indicators
        for i in range(5):
            fx = x + i * 25
            color = self.config.COLOR_GREEN if i < count else self.config.COLOR_RED
            cv2.rectangle(img, (fx, y), (fx+20, y+30), color, -1)
            cv2.rectangle(img, (fx, y), (fx+20, y+30), 
                         self.config.COLOR_WHITE, 1)
        
        cv2.putText(img, f"{count}", (x+130, y+25),
                   self.config.FONT, 0.8, self.config.COLOR_WHITE, 2)
        
        return y + 40
    
    def draw_event_panel(self, img, pos):
        """Draw event indicator"""
        x, y = pos
        elapsed = time.time() - self.last_event_time
        
        if elapsed < self.event_display_duration:
            fade = 1.0 - (elapsed / self.event_display_duration)
            pulse = int(5 * fade)
            
            cv2.rectangle(img, (x-pulse, y-pulse), 
                         (x+220+pulse, y+40+pulse),
                         self.config.COLOR_RED, 2)
            
            y = self.draw_text_bg(img, "⚡ EVENT TRIGGERED ⚡", (x+10, y+25),
                                 scale=0.5, color=self.config.COLOR_RED)
        else:
            y = self.draw_text_bg(img, "Event: Waiting...", (x, y+20),
                                 color=self.config.COLOR_WHITE)
        
        return y + 10
    
    def run(self):
        """Main visualization loop"""
        print("\n" + "="*60)
        print("Concordia Gesture Tracker")
        print("="*60)
        print("\nControls: Q=Quit | R=Reset | ESC=Exit")
        print("="*60 + "\n")
        
        try:
            while True:
                success, frame = self.camera.read_frame()
                if not success or frame is None:
                    time.sleep(0.1)
                    continue
                
                # Convert and flip
                frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
                if self.config.FLIP_HORIZONTAL:
                    frame_bgr = cv2.flip(frame_bgr, 1)
                
                # Dark overlay
                overlay = frame_bgr.copy()
                cv2.rectangle(overlay, (0, 0), (480, frame_bgr.shape[0]),
                             (0, 0, 0), -1)
                frame_bgr = cv2.addWeighted(overlay, 0.7, frame_bgr, 0.3, 0)
                
                # Draw panels in two columns
                m = self.config.MARGIN
                
                # Left column
                y = m + 20
                y = self.draw_hand_panel(frame_bgr, (m, y), 'left')
                y += 10
                y = self.draw_hand_panel(frame_bgr, (m, y), 'right')
                
                # Right column
                y = m + 20
                y = self.draw_head_panel(frame_bgr, (240, y))
                y += 10
                y = self.draw_spatial_panel(frame_bgr, (240, y))
                y += 10
                y = self.draw_state_panel(frame_bgr, (240, y))
                y += 10
                y = self.draw_event_panel(frame_bgr, (240, y))
                
                cv2.imshow(self.config.WINDOW_NAME, frame_bgr)
                
                key = cv2.waitKey(1) & 0xFF
                if key in [ord('q'), ord('Q'), 27]:
                    break
                
        except KeyboardInterrupt:
            print("\nInterrupted")
        finally:
            cv2.destroyAllWindows()
            print("✅ Visualization stopped")