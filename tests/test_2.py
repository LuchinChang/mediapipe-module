"""
Improved Real-time Gesture Test with Both Hands Support
Shows continuous output and debug information
"""

import cv2
import mediapipe as mp
import time
import math
from collections import deque


class ImprovedGestureTracker:
    """Real-time gesture tracking with visual feedback"""
    
    def __init__(self):
        # Initialize MediaPipe Hands
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            model_complexity=1,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        # Initialize camera
        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        
        # State tracking
        self.last_finger_count = -1
        self.last_gesture = ""
        self.event_time = 0
        
        # Movement history for graphing
        self.left_x_history = deque(maxlen=100)
        self.right_x_history = deque(maxlen=100)
        
        # Colors (BGR)
        self.GREEN = (0, 255, 0)
        self.BLUE = (255, 0, 0)
        self.RED = (0, 0, 255)
        self.YELLOW = (0, 255, 255)
        self.WHITE = (255, 255, 255)
        self.BLACK = (0, 0, 0)
        
        print("=" * 70)
        print("🎯 IMPROVED CONCORDIA GESTURE TRACKER")
        print("=" * 70)
        print("\n✅ Works with BOTH hands (left or right)")
        print("✅ Continuous output updates")
        print("✅ Better finger/fist detection")
        print("\nControls:")
        print("  Q - Quit")
        print("  SPACE - Reset")
        print("\nShow EITHER hand to the camera!")
        print("=" * 70)
        print()
    
    def count_fingers(self, hand_landmarks, handedness):
        """
        Count extended fingers with improved logic
        Returns: number of extended fingers (0-5)
        """
        # Get landmark positions
        landmarks = hand_landmarks.landmark
        
        # Finger tip and joint indices
        finger_tips = [4, 8, 12, 16, 20]  # Thumb, Index, Middle, Ring, Pinky
        finger_pips = [3, 6, 10, 14, 18]  # PIP joints
        
        extended_count = 0
        
        # Check each finger
        for i, (tip_idx, pip_idx) in enumerate(zip(finger_tips, finger_pips)):
            tip = landmarks[tip_idx]
            pip = landmarks[pip_idx]
            
            if i == 0:  # Thumb (different logic)
                # Thumb extended if tip is further from palm than PIP
                wrist = landmarks[0]
                if handedness == "Right":
                    # Right hand: thumb extends to the right
                    extended = tip.x < pip.x
                else:
                    # Left hand: thumb extends to the left
                    extended = tip.x > pip.x
            else:  # Other fingers
                # Finger extended if tip is above PIP (lower y value = higher position)
                extended = tip.y < pip.y
            
            if extended:
                extended_count += 1
        
        return extended_count
    
    def recognize_gesture(self, finger_count):
        """Recognize gesture based on finger count"""
        gestures = {
            0: "✊ FIST / CLOSED",
            1: "☝️ ONE FINGER / POINTING",
            2: "✌️ TWO FINGERS / PEACE",
            3: "🤟 THREE FINGERS",
            4: "🤘 FOUR FINGERS",
            5: "🖐️ OPEN HAND / HIGH FIVE"
        }
        return gestures.get(finger_count, f"? {finger_count} fingers")
    
    def check_fist_event(self, finger_count):
        """Check if fist close event should trigger"""
        # Fist close: going from 5 or 4 fingers to 0 or 1
        if self.last_finger_count >= 4 and finger_count <= 1:
            if time.time() - self.event_time > 1.0:  # Cooldown
                self.event_time = time.time()
                return True
        return False
    
    def draw_text_bg(self, image, text, pos, scale=0.7, color=None):
        """Draw text with black background"""
        if color is None:
            color = self.GREEN
        
        x, y = pos
        font = cv2.FONT_HERSHEY_SIMPLEX
        thickness = 2
        
        (w, h), baseline = cv2.getTextSize(text, font, scale, thickness)
        cv2.rectangle(image, (x-5, y-h-5), (x+w+5, y+baseline+5), self.BLACK, -1)
        cv2.putText(image, text, (x, y), font, scale, color, thickness)
        
        return y + h + 15
    
    def draw_info_panel(self, image, hand_data):
        """Draw information panel for detected hand"""
        x, y = 20, 40
        
        if not hand_data:
            y = self.draw_text_bg(image, "No hand detected", (x, y), color=self.RED)
            y = self.draw_text_bg(image, "Show your hand to the camera!", (x, y), 
                                 color=self.YELLOW)
            return
        
        # Hand info
        handedness = hand_data['handedness']
        finger_count = hand_data['fingers']
        gesture = hand_data['gesture']
        wrist_x = hand_data['wrist_x']
        wrist_y = hand_data['wrist_y']
        
        # Title
        y = self.draw_text_bg(image, f"=== {handedness.upper()} HAND DETECTED ===", 
                             (x, y), scale=0.9, color=self.YELLOW)
        y += 5
        
        # Finger count with visual
        finger_text = f"Fingers: {finger_count}"
        y = self.draw_text_bg(image, finger_text, (x, y), scale=1.0, color=self.GREEN)
        
        # Draw finger indicators
        finger_y = y + 10
        for i in range(5):
            fx = x + i * 35
            color = self.GREEN if i < finger_count else self.RED
            cv2.circle(image, (fx + 15, finger_y), 12, color, -1)
            cv2.putText(image, str(i+1), (fx + 10, finger_y + 5),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, self.WHITE, 1)
        y = finger_y + 30
        
        # Gesture
        y = self.draw_text_bg(image, f"Gesture: {gesture}", (x, y), 
                             scale=0.8, color=self.BLUE)
        
        # Position
        y = self.draw_text_bg(image, f"Position X: {wrist_x:.3f}", (x, y), 
                             color=self.WHITE)
        y = self.draw_text_bg(image, f"Position Y: {wrist_y:.3f}", (x, y), 
                             color=self.WHITE)
        
        # Movement bar
        bar_width = 300
        bar_height = 30
        bar_x = x
        bar_y = y + 10
        
        cv2.rectangle(image, (bar_x, bar_y), (bar_x + bar_width, bar_y + bar_height),
                     self.WHITE, 2)
        
        fill_width = int(bar_width * wrist_x)
        if fill_width > 0:
            cv2.rectangle(image, (bar_x + 2, bar_y + 2),
                         (bar_x + fill_width - 2, bar_y + bar_height - 2),
                         self.BLUE, -1)
        
        y = bar_y + bar_height + 20
        
        # Event indicator
        time_since_event = time.time() - self.event_time
        if time_since_event < 1.5:
            pulse = 1.0 - (time_since_event / 1.5)
            size = int(10 * pulse)
            
            event_text = "🎯 FIST CLOSE EVENT! 🎯"
            y = self.draw_text_bg(image, event_text, (x, y), 
                                 scale=1.0, color=self.RED)
            
            # Pulsing box
            cv2.rectangle(image, (x - size, y - 40 - size),
                         (x + 400 + size, y + size),
                         self.RED, 3)
    
    def draw_statistics(self, image, fps):
        """Draw statistics in corner"""
        h, w = image.shape[:2]
        x = w - 200
        y = 30
        
        self.draw_text_bg(image, f"FPS: {fps:.0f}", (x, y), color=self.YELLOW)
        
        # Instructions
        y = h - 80
        x = 20
        self.draw_text_bg(image, "Controls: Q=Quit, SPACE=Reset", 
                         (x, y), scale=0.5, color=self.WHITE)
    
    def run(self):
        """Main loop"""
        frame_count = 0
        start_time = time.time()
        
        try:
            while self.cap.isOpened():
                success, image = self.cap.read()
                if not success:
                    print("Failed to capture frame")
                    break
                
                # Flip for selfie view
                image = cv2.flip(image, 1)
                
                # Convert to RGB
                image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                
                # Process
                results = self.hands.process(image_rgb)
                
                # Prepare hand data
                hand_data = None
                
                # Draw hand landmarks
                if results.multi_hand_landmarks and results.multi_handedness:
                    for hand_landmarks, handedness_info in zip(
                        results.multi_hand_landmarks, 
                        results.multi_handedness
                    ):
                        # Draw skeleton
                        self.mp_drawing.draw_landmarks(
                            image,
                            hand_landmarks,
                            self.mp_hands.HAND_CONNECTIONS,
                            self.mp_drawing_styles.get_default_hand_landmarks_style(),
                            self.mp_drawing_styles.get_default_hand_connections_style()
                        )
                        
                        # Get handedness
                        handedness = handedness_info.classification[0].label
                        
                        # Count fingers
                        finger_count = self.count_fingers(hand_landmarks, handedness)
                        
                        # Recognize gesture
                        gesture = self.recognize_gesture(finger_count)
                        
                        # Check for fist event
                        if self.check_fist_event(finger_count):
                            print(f"\n🎯 FIST CLOSE EVENT TRIGGERED! (from {self.last_finger_count} to {finger_count} fingers)")
                        
                        # Get wrist position
                        wrist = hand_landmarks.landmark[0]
                        
                        # Store hand data
                        hand_data = {
                            'handedness': handedness,
                            'fingers': finger_count,
                            'gesture': gesture,
                            'wrist_x': wrist.x,
                            'wrist_y': wrist.y
                        }
                        
                        # Print updates when finger count changes
                        if finger_count != self.last_finger_count:
                            print(f"👆 {handedness} hand: {finger_count} fingers - {gesture}")
                            self.last_finger_count = finger_count
                        
                        # Store movement history
                        if handedness == "Left":
                            self.left_x_history.append(wrist.x)
                        else:
                            self.right_x_history.append(wrist.x)
                        
                        # Draw crosshair at wrist
                        h, w = image.shape[:2]
                        cx = int(wrist.x * w)
                        cy = int(wrist.y * h)
                        cv2.drawMarker(image, (cx, cy), self.YELLOW,
                                     cv2.MARKER_CROSS, 30, 3)
                
                # Draw info panel
                self.draw_info_panel(image, hand_data)
                
                # Calculate FPS
                frame_count += 1
                elapsed = time.time() - start_time
                fps = frame_count / elapsed if elapsed > 0 else 0
                
                # Draw statistics
                self.draw_statistics(image, fps)
                
                # Show image
                cv2.imshow('Concordia Gesture Tracker', image)
                
                # Handle keys
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q') or key == ord('Q'):
                    break
                elif key == ord(' '):
                    print("\n🔄 Reset")
                    self.last_finger_count = -1
                    self.left_x_history.clear()
                    self.right_x_history.clear()
                    frame_count = 0
                    start_time = time.time()
                elif key == 27:  # ESC
                    break
        
        except KeyboardInterrupt:
            print("\n\nInterrupted by user")
        
        finally:
            # Cleanup
            print("\n👋 Shutting down...")
            self.hands.close()
            self.cap.release()
            cv2.destroyAllWindows()
            print("✅ Done!")


def main():
    """Entry point"""
    tracker = ImprovedGestureTracker()
    tracker.run()


if __name__ == "__main__":
    main()