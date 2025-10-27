"""
MediaPipe Hands interface for gesture recognition
"""

import mediapipe as mp
import logging
from typing import Optional, Dict, List, Tuple
import numpy as np
import time

from .camera_input import CameraInput

logger = logging.getLogger(__name__)


class MediaPipeManager:
    """
    Wrapper for MediaPipe Hands tracking
    """
    
    def __init__(self, config: dict):
        """
        Initialize MediaPipe Hands
        
        Args:
            config: Configuration dictionary with camera and mediapipe settings
        """
        self.config = config
        
        # Initialize camera
        cam_config = config.get('camera', {})
        self.camera = CameraInput(
            device_id=cam_config.get('device_id', 0),
            width=cam_config.get('width', 640),
            height=cam_config.get('height', 480),
            fps=cam_config.get('fps', 30)
        )
        
        # Initialize MediaPipe Hands
        hands_config = config.get('mediapipe', {}).get('hands', {})
        logger.info("Initializing MediaPipe Hands...")
        
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=hands_config.get('static_image_mode', False),
            max_num_hands=hands_config.get('max_num_hands', 1),
            model_complexity=hands_config.get('model_complexity', 1),
            min_detection_confidence=hands_config.get('min_detection_confidence', 0.5),
            min_tracking_confidence=hands_config.get('min_tracking_confidence', 0.5)
        )
        
        self.last_detection_time = None
        self.tracking_lost_count = 0
        
        # Initialize camera
        if not self.camera.initialize():
            raise RuntimeError("Failed to initialize camera")
    
    def get_frame(self) -> Tuple[Optional[np.ndarray], Optional[Dict], Optional[str]]:
        """
        Get a frame and extract hand landmarks
        
        Returns:
            Tuple of (image, landmarks_dict, handedness)
            landmarks_dict format: {
                'left_hand': [(x, y, z), ...] or None
            }
        """
        # Read frame from camera
        success, image = self.camera.read_frame()
        if not success or image is None:
            return None, None, None
        
        # Process with MediaPipe
        try:
            # To improve performance, mark the image as not writeable
            image.flags.writeable = False
            results = self.hands.process(image)
            image.flags.writeable = True
            
            # Extract landmarks
            landmarks_dict = {'left_hand': None}
            handedness = None
            
            if results.multi_hand_landmarks and results.multi_handedness:
                # Get the first hand
                hand_landmarks = results.multi_hand_landmarks[0]
                hand_handedness = results.multi_handedness[0]
                
                # Determine if it's left or right hand
                handedness = hand_handedness.classification[0].label.lower()  # 'left' or 'right'
                
                # Extract landmarks as list of tuples
                landmarks = []
                for landmark in hand_landmarks.landmark:
                    landmarks.append((landmark.x, landmark.y, landmark.z))
                
                # Store in dict (we're only tracking left hand for now)
                if handedness == 'left':
                    landmarks_dict['left_hand'] = landmarks
                    self.last_detection_time = time.time()
                    self.tracking_lost_count = 0
                else:
                    # Right hand detected but we're only tracking left
                    landmarks_dict['left_hand'] = None
            else:
                # No hand detected
                self.tracking_lost_count += 1
                if self.tracking_lost_count % 30 == 1:  # Log every 30 frames
                    logger.debug("Hand tracking lost")
            
            return image, landmarks_dict, handedness
            
        except Exception as e:
            logger.error(f"MediaPipe processing error: {e}")
            return image, None, None
    
    def release(self):
        """Release resources"""
        if self.hands:
            self.hands.close()
        self.camera.release()
        logger.info("MediaPipe manager released")
