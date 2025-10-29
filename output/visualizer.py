"""
Real-time visualization for gesture tracking with MediaPipe landmarks
"""

import cv2
import numpy as np
import time
from typing import Dict
from dataclasses import dataclass
import mediapipe as mp


@dataclass
class VisualizationConfig:
    """Configuration for visualization"""
    WINDOW_NAME: str = "Concordia Gesture Tracker"
    FLIP_HORIZONTAL: bool = False
    
    # Colors
    COLOR_GREEN: tuple = (0, 255, 0)
    COLOR_BLUE: tuple = (255, 0, 0)
    COLOR_RED: tuple = (0, 0, 255)
    COLOR_YELLOW: tuple = (0, 255, 255)
    COLOR_CYAN: tuple = (255, 255, 0)
    COLOR_MAGENTA: tuple = (255, 0, 255)
    COLOR_WHITE: tuple = (255, 255, 255)
    COLOR_BLACK: tuple = (0, 0, 0)
    COLOR_GRAY: tuple = (200, 200, 200)
    COLOR_DARK_GRAY: tuple = (50, 50, 50)
    COLOR_SIDEBAR_BG: tuple = (20, 20, 20)
    COLOR_TITLE: tuple = (100, 200, 255)
    COLOR_EVENT_FADE: tuple = (255, 100, 100)
    
    FONT: int = cv2.FONT_HERSHEY_SIMPLEX
    FONT_SCALE_TITLE: float = 0.6
    FONT_SCALE_SECTION: float = 0.5
    FONT_SCALE_NORMAL: float = 0.4
    FONT_SCALE_SMALL: float = 0.35
    FONT_THICKNESS: int = 1
    FONT_THICKNESS_TITLE: int = 2
    
    SIDEBAR_WIDTH: int = 280
    SIDEBAR_ALPHA: float = 0.85
    MARGIN: int = 5


class GestureVisualizer:
    """Compact real-time visualization with landmarks"""
    
    def __init__(self, gesture_tracker, config=None):
        self.config = config or VisualizationConfig()
        self.tracker = gesture_tracker
        self.mp_hands = mp.solutions.hands
        self.mp_face = mp.solutions.face_mesh
        self.mp_draw = mp.solutions.drawing_utils
        self.mp_draw_styles = mp.solutions.drawing_styles
        
        # Compact value tracking
        self.values: Dict[str, float] = {}
        self.events: list = []  # Recent events [(name, timestamp), ...]
        self.event_history_length = 5
        
        # Register callbacks
        self.tracker.on_movement(self._on_movement)
        self.tracker.on_state(self._on_state)
        self.tracker.on_event(self._on_event)
        
        self.camera = self.tracker.mediapipe_manager.camera
        
    def _on_movement(self, data):
        self.values[data['name']] = data['value']
    
    def _on_state(self, data):
        self.values[data['name']] = data['value']
    
    def _on_event(self, data):
        if data.get('triggered'):
            self.events.insert(0, (data['name'], time.time()))
            self.events = self.events[:self.event_history_length]
    
    def draw_landmarks(self, frame, landmarks_dict):
        """Draw MediaPipe landmarks on frame"""
        if not landmarks_dict:
            return
        
        h, w = frame.shape[:2]
        
        # Draw hands
        for hand_key in ['left_hand', 'right_hand']:
            hand_lms = landmarks_dict.get(hand_key)
            if hand_lms:
                from mediapipe.framework.formats import landmark_pb2
                
                landmark_list = landmark_pb2.NormalizedLandmarkList()
                for lm in hand_lms:
                    landmark = landmark_list.landmark.add()
                    landmark.x = lm[0]
                    landmark.y = lm[1]
                    landmark.z = lm[2]
                
                self.mp_draw.draw_landmarks(
                    frame, landmark_list, self.mp_hands.HAND_CONNECTIONS,
                    self.mp_draw_styles.get_default_hand_landmarks_style(),
                    self.mp_draw_styles.get_default_hand_connections_style()
                )
        
        # Draw face landmarks (key points for tracking)
        face_lms = landmarks_dict.get('face')
        if face_lms and len(face_lms) >= 468:
            # Eyes (vertical points for open/close detection)
            eye_points = [160, 158, 153, 144,  # Left eye vertical
                        387, 385, 380, 373]  # Right eye vertical
            # Eyebrows
            eyebrow_points = [70, 63, 105, 66, 107,      # Left eyebrow
                            300, 293, 334, 296, 336]   # Right eyebrow
            # Mouth (vertical and horizontal for aspect ratio)
            mouth_points = [13, 14, 61, 291]  # top, bottom, left, right
            # Nose
            nose_points = [1]
            
            all_points = eye_points + eyebrow_points + mouth_points + nose_points
            
            for idx in all_points:
                if idx < len(face_lms):
                    x, y = int(face_lms[idx][0] * w), int(face_lms[idx][1] * h)
                    # Color code: yellow for eyes, cyan for eyebrows, magenta for mouth, white for nose
                    if idx in eye_points:
                        color = self.config.COLOR_YELLOW
                    elif idx in eyebrow_points:
                        color = self.config.COLOR_CYAN
                    elif idx in mouth_points:
                        color = self.config.COLOR_MAGENTA
                    else:
                        color = self.config.COLOR_WHITE
                    cv2.circle(frame, (x, y), 2, color, -1)
        
    def _draw_compact_section(self, frame, x, y, title, items, color):
        """Draw a compact section with title and items"""
        cv2.putText(frame, title, (x, y), self.config.FONT, 
                   self.config.FONT_SCALE_SECTION, color, self.config.FONT_THICKNESS)
        y += 18
        
        for label, value in items:
            text = f"{label}: {value}"
            cv2.putText(frame, text, (x, y), self.config.FONT, 
                       self.config.FONT_SCALE_SMALL, self.config.COLOR_GRAY, 
                       self.config.FONT_THICKNESS)
            y += 16
        
        return y
    
    def run(self):
        """Main visualization loop"""
        print("\n" + "="*60)
        print("Concordia Gesture Tracker - Press Q to quit")
        print("="*60 + "\n")
        
        # Create info panel image
        info_height = 600
        info_width = 300
        
        try:
            while True:
                success, frame = self.camera.read_frame()
                if not success or frame is None:
                    time.sleep(0.01)
                    continue
                
                # Get landmarks
                _, raw_landmarks = self.tracker.mediapipe_manager.get_landmarks()
                
                # Convert and flip camera frame
                frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
                if self.config.FLIP_HORIZONTAL:
                    frame_bgr = cv2.flip(frame_bgr, 1)
                
                # Draw landmarks on camera frame
                if raw_landmarks:
                    if self.config.FLIP_HORIZONTAL:
                        flipped_lms = {}
                        for key, lms in raw_landmarks.items():
                            if lms:
                                flipped_lms[key] = [(1-lm[0], lm[1], lm[2]) for lm in lms]
                        self.draw_landmarks(frame_bgr, flipped_lms)
                    else:
                        self.draw_landmarks(frame_bgr, raw_landmarks)
                
                # Update face features
                features = self.tracker.feature_extractor.head_features.extract(
                    {'face': raw_landmarks.get('face') if raw_landmarks else None}
                )
                self.values.update({
                    'left_eye_aspect': features.get('left_eye_aspect_ratio', 0),
                    'right_eye_aspect': features.get('right_eye_aspect_ratio', 0),
                    'mouth_aspect': features.get('mouth_aspect_ratio', 0),
                    'brow_height': features.get('eyebrow_height', 0),
                })
                
                # Create separate info panel
                info_panel = np.zeros((info_height, info_width, 3), dtype=np.uint8)
                info_panel[:] = self.config.COLOR_SIDEBAR_BG
                self._draw_info_panel(info_panel)
                
                # Show both windows
                cv2.imshow(self.config.WINDOW_NAME, frame_bgr)
                cv2.imshow("Info Panel", info_panel)
                
                if cv2.waitKey(1) & 0xFF in [ord('q'), ord('Q'), 27]:
                    break
                
        except KeyboardInterrupt:
            print("\nInterrupted")
        finally:
            cv2.destroyAllWindows()
            print("✅ Visualization stopped")

    def _draw_info_panel(self, panel):
        """Draw info on separate panel"""
        x, y = self.config.MARGIN, 20
        
        # Title
        cv2.putText(panel, "CONCORDIA", (x, y), self.config.FONT, 
                self.config.FONT_SCALE_TITLE, self.config.COLOR_TITLE, 
                self.config.FONT_THICKNESS_TITLE)
        y += 30
        
        # Sections (same as before but without sidebar overlay)
        y = self._draw_compact_section(panel, x, y, "HANDS", [
            ("L X/Y", f"{self.values.get('left_hand_x', 0):.2f} / {self.values.get('left_hand_y', 0):.2f}"),
            ("L Z/Pinch", f"{self.values.get('left_hand_z', 0):.2f} / {self.values.get('left_hand_pinch', 0):.2f}"),
            ("R X/Y", f"{self.values.get('right_hand_x', 0):.2f} / {self.values.get('right_hand_y', 0):.2f}"),
            ("R Z/Pinch", f"{self.values.get('right_hand_z', 0):.2f} / {self.values.get('right_hand_pinch', 0):.2f}"),
            ("Distance", f"{self.values.get('hand_distance', 0):.2f}"),
        ], self.config.COLOR_GREEN)
        
        y += 10
        y = self._draw_compact_section(panel, x, y, "HEAD", [
            ("X / Y", f"{self.values.get('head_x', 0.5):.2f} / {self.values.get('head_y', 0.5):.2f}"),
        ], self.config.COLOR_YELLOW)
        
        y += 10
        y = self._draw_compact_section(panel, x, y, "FACE", [
            ("L Eye", f"{self.values.get('left_eye_aspect', 0):.2f}"),
            ("R Eye", f"{self.values.get('right_eye_aspect', 0):.2f}"),
            ("Mouth", f"{self.values.get('mouth_aspect', 0):.2f}"),
            ("Brow", f"{self.values.get('brow_height', 0):.2f}"),
        ], self.config.COLOR_CYAN)
        
        y += 10
        
        # State
        fingers = int(self.values.get('left_hand_finger_count', 0))
        cv2.putText(panel, "STATE", (x, y), self.config.FONT, 
                self.config.FONT_SCALE_SECTION, self.config.COLOR_WHITE, 
                self.config.FONT_THICKNESS)
        y += 20
        for i in range(5):
            color = self.config.COLOR_GREEN if i < fingers else self.config.COLOR_DARK_GRAY
            cv2.rectangle(panel, (x + i*25, y), (x + i*25 + 20, y + 25), color, -1)
            cv2.rectangle(panel, (x + i*25, y), (x + i*25 + 20, y + 25), 
                        self.config.COLOR_WHITE, 1)
        y += 35
        
        # Events
        cv2.putText(panel, "EVENTS", (x, y), self.config.FONT, 
                self.config.FONT_SCALE_SECTION, self.config.COLOR_EVENT_FADE, 
                self.config.FONT_THICKNESS)
        y += 20
        for event_name, event_time in self.events[:3]:
            age = time.time() - event_time
            if age < 2.0:
                alpha = max(0, 1.0 - age / 2.0)
                color = (int(100 * alpha), int(100 * alpha), int(255 * alpha))
                short_name = event_name.replace('_', ' ')[:25]
                cv2.putText(panel, f"• {short_name}", (x, y), 
                        self.config.FONT, self.config.FONT_SCALE_SMALL, 
                        color, self.config.FONT_THICKNESS)
                y += 16