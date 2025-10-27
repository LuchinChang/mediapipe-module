"""
MediaPipe interface for gesture recognition
"""

import mediapipe as mp
import logging
from typing import Optional, Dict, List, Tuple
import numpy as np
import time

from .camera_input import CameraInput

logger = logging.getLogger(__name__)


class MediaPipeManager:
    """Wrapper for MediaPipe Hands and Face Mesh tracking"""
    
    def __init__(self, config: dict):
        """
        Initialize MediaPipe Hands and Face Mesh
        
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
            max_num_hands=2,  # Track both hands
            model_complexity=hands_config.get('model_complexity', 1),
            min_detection_confidence=hands_config.get('min_detection_confidence', 0.5),
            min_tracking_confidence=hands_config.get('min_tracking_confidence', 0.5)
        )
        
        # Initialize MediaPipe Face Mesh
        face_config = config.get('mediapipe', {}).get('face_mesh', {})
        logger.info("Initializing MediaPipe Face Mesh...")
        
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=1,
            refine_landmarks=False,
            min_detection_confidence=face_config.get('min_detection_confidence', 0.5),
            min_tracking_confidence=face_config.get('min_tracking_confidence', 0.5)
        )
        
        self.last_detection_time = None
        self.tracking_lost_count = 0
        
        # Initialize camera
        if not self.camera.initialize():
            raise RuntimeError("Failed to initialize camera")
    
    def get_frame(self) -> Tuple[Optional[np.ndarray], Optional[Dict]]:
        """
        Get a frame and extract hand and face landmarks
        
        Returns:
            Tuple of (image, landmarks_dict)
            landmarks_dict format: {
                'left_hand': [(x, y, z), ...] or None,
                'right_hand': [(x, y, z), ...] or None,
                'face': [(x, y, z), ...] or None
            }
        """
        success, image = self.camera.read_frame()
        if not success or image is None:
            return None, None
        
        try:
            image.flags.writeable = False
            
            # Process hands
            hands_results = self.hands.process(image)
            
            # Process face
            face_results = self.face_mesh.process(image)
            
            image.flags.writeable = True
            
            # Initialize landmarks dict
            landmarks_dict = {
                'left_hand': None,
                'right_hand': None,
                'face': None
            }
            
            # Extract hand landmarks
            if hands_results.multi_hand_landmarks and hands_results.multi_handedness:
                for hand_landmarks, hand_handedness in zip(
                    hands_results.multi_hand_landmarks,
                    hands_results.multi_handedness
                ):
                    handedness = hand_handedness.classification[0].label.lower()
                    
                    landmarks = [
                        (lm.x, lm.y, lm.z) for lm in hand_landmarks.landmark
                    ]
                    
                    if handedness == 'left':
                        landmarks_dict['left_hand'] = landmarks
                    elif handedness == 'right':
                        landmarks_dict['right_hand'] = landmarks
                
                self.last_detection_time = time.time()
                self.tracking_lost_count = 0
            else:
                self.tracking_lost_count += 1
            
            # Extract face landmarks
            if face_results.multi_face_landmarks:
                face_landmarks = face_results.multi_face_landmarks[0]
                landmarks_dict['face'] = [
                    (lm.x, lm.y, lm.z) for lm in face_landmarks.landmark
                ]
            
            return image, landmarks_dict
            
        except Exception as e:
            logger.error(f"MediaPipe processing error: {e}")
            return image, None
    
    def release(self):
        """Release resources"""
        if self.hands:
            self.hands.close()
        if self.face_mesh:
            self.face_mesh.close()
        self.camera.release()
        logger.info("MediaPipe manager released")