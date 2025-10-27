"""
Camera input management for the gesture recognition system
"""

import cv2
import logging
from typing import Optional, Tuple
import numpy as np

logger = logging.getLogger(__name__)


class CameraInput:
    """
    Manages webcam input for the gesture recognition system
    """
    
    def __init__(self, device_id: int = 0, width: int = 640, height: int = 480, fps: int = 30, flip_horizontal: bool = True):
        """
        Initialize camera input
        
        Args:
            device_id: Camera device ID (default 0 for primary webcam)
            width: Frame width in pixels
            height: Frame height in pixels
            fps: Target frames per second
        """
        self.device_id = device_id
        self.width = width
        self.height = height
        self.fps = fps
        self.flip_horizontal = flip_horizontal
        self.cap: Optional[cv2.VideoCapture] = None
        
    def initialize(self) -> bool:
        """
        Initialize the camera
        
        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info(f"Starting camera (device {self.device_id}, {self.width}x{self.height} @ {self.fps}fps)")
            self.cap = cv2.VideoCapture(self.device_id)
            
            if not self.cap.isOpened():
                logger.error("Failed to open camera")
                return False
            
            # Set camera properties
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
            self.cap.set(cv2.CAP_PROP_FPS, self.fps)
            
            logger.info("Camera initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Camera initialization error: {e}")
            return False
    
    def read_frame(self) -> Tuple[bool, Optional[np.ndarray]]:
        """
        Read a frame from the camera
        
        Returns:
            Tuple of (success, frame) where frame is RGB format
        """
        if self.cap is None or not self.cap.isOpened():
            return False, None
        
        try:
            success, frame = self.cap.read()
            if not success:
                return False, None
            
            # Flip horizontally for selfie view
            if self.flip_horizontal:
                frame = cv2.flip(frame, 1)
            
            # Convert BGR to RGB for MediaPipe
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            return True, frame_rgb
            
        except Exception as e:
            logger.error(f"Frame read error: {e}")
            return False, None
    
    def release(self):
        """Release camera resources"""
        if self.cap is not None:
            self.cap.release()
            logger.info("Camera released")
