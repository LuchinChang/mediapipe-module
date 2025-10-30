"""
Simple visualizer - CV2 for camera, terminal for status
"""
import sys
import cv2
import numpy as np
import time
import mediapipe as mp

class SimpleVisualizer:
    def __init__(self, gesture_tracker, flip_horizontal=False):
        self.tracker = gesture_tracker
        self.flip_horizontal = flip_horizontal
        self.camera = gesture_tracker.mediapipe_manager.camera
        
        self.mp_hands = mp.solutions.hands
        self.mp_draw = mp.solutions.drawing_utils
        self.mp_draw_styles = mp.solutions.drawing_styles
        
        self.values = {}
        self.events = []  # Keep event history
        self.last_print = 0
        self.print_interval = 0.01

        # Register callbacks
        self.tracker.on_movement(lambda d: self.values.update({d['name']: d['value']}))
        self.tracker.on_state(lambda d: self.values.update({d['name']: d['value']}))
        self.tracker.on_event(self._on_event)
    
    def _on_event(self, data):
        if data.get('triggered'):
            self.events.insert(0, (data['name'], time.time()))
            self.events = self.events[:10]  # Keep last 5
    
    def _draw_landmarks(self, frame, landmarks_dict):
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
                    landmark.x, landmark.y, landmark.z = lm[0], lm[1], lm[2]
                
                self.mp_draw.draw_landmarks(
                    frame, landmark_list, self.mp_hands.HAND_CONNECTIONS,
                    self.mp_draw_styles.get_default_hand_landmarks_style(),
                    self.mp_draw_styles.get_default_hand_connections_style()
                )
        
        # Draw face points
        face_lms = landmarks_dict.get('face')
        if face_lms and len(face_lms) >= 468:
            points = {160, 158, 153, 144, 387, 385, 380, 373,  # eyes
                     70, 63, 105, 66, 107, 300, 293, 334, 296, 336,  # brows
                     13, 14, 61, 291, 1}  # mouth, nose
            
            for idx in points:
                if idx < len(face_lms):
                    x, y = int(face_lms[idx][0] * w), int(face_lms[idx][1] * h)
                    cv2.circle(frame, (x, y), 2, (0, 255, 255), -1)
    
    def _print_status(self):
        sys.stdout.write('\033[2J\033[H')
        
        print("="*60)
        print(f"LEFT  | X:{self.values.get('left_hand_x', 0):.2f} Y:{self.values.get('left_hand_y', 0):.2f} "
            f"Z:{self.values.get('left_hand_z', 0):.2f} Pinch:{self.values.get('left_hand_pinch', 0):.2f} "
            f"Fingers:{int(self.values.get('left_hand_finger_count', 0))}")
        print(f"RIGHT | X:{self.values.get('right_hand_x', 0):.2f} Y:{self.values.get('right_hand_y', 0):.2f} "
            f"Z:{self.values.get('right_hand_z', 0):.2f} Pinch:{self.values.get('right_hand_pinch', 0):.2f} "
            f"Fingers:{int(self.values.get('right_hand_finger_count', 0))}")
        print(f"HEAD  | X:{self.values.get('head_x', 0.5):.2f} Y:{self.values.get('head_y', 0.5):.2f}")
        print(f"FACE  | Eyes:{self.values.get('left_eye', 0):.2f}/{self.values.get('right_eye', 0):.2f} "
            f"Mouth:{self.values.get('mouth', 0):.2f} Brow:{self.values.get('brow', 0):.2f}")
        print("="*60)
        print("RECENT EVENTS:")
        for event_name, event_time in self.events:
            age = time.time() - event_time
            # print(f"  • {event_name.replace('_', ' ')} ({age:.1f}s ago)")
            print(f"  • {event_name.replace('_', ' ')}")
        print("\nPress Q to quit")
        sys.stdout.flush()
        
    def run(self):
        print("\nConcordia - Press Q to quit\n")
        
        try:
            while True:
                success, frame = self.camera.read_frame()
                if not success or frame is None:
                    time.sleep(0.01)
                    continue
                
                _, raw_landmarks = self.tracker.mediapipe_manager.get_landmarks()
                
                frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
                if self.flip_horizontal:
                    frame_bgr = cv2.flip(frame_bgr, 1)
                
                if raw_landmarks:
                    if self.flip_horizontal:
                        flipped = {k: [(1-lm[0], lm[1], lm[2]) for lm in v] if v else None 
                                  for k, v in raw_landmarks.items()}
                        self._draw_landmarks(frame_bgr, flipped)
                    else:
                        self._draw_landmarks(frame_bgr, raw_landmarks)
                
                cv2.imshow("Concordia", frame_bgr)
                
                # Print status periodically
                now = time.time()
                if now - self.last_print > self.print_interval:
                    self._print_status()
                    self.last_print = now
                
                if cv2.waitKey(1) & 0xFF in [ord('q'), ord('Q'), 27]:
                    break
        
        finally:
            cv2.destroyAllWindows()
            print("\n✅ Stopped")