"""
Main GestureTracker interface for the gesture recognition system
"""

import yaml
import logging
import threading
import time
from pathlib import Path
from typing import Optional, Callable, Dict

from core import MediaPipeManager
from filtering import FilterManager
from features import FeatureExtractor
from gestures import (
    LeftHandXMovement,
    LeftHandFingerCountState,
    LeftHandFistCloseEvent
)
from output import OutputManager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class GestureTracker:
    """
    Main interface for the gesture recognition system
    
    Coordinates all components and provides a simple API for users
    """
    
    def __init__(self, config_path: str = "config/default_config.yaml"):
        """
        Initialize the gesture tracker
        
        Args:
            config_path: Path to configuration YAML file
        """
        # Load configuration
        self.config = self._load_config(config_path)
        logger.info("Initializing GestureTracker...")
        
        # Initialize components
        logger.info("Initializing MediaPipe Hands...")
        self.mediapipe_manager = MediaPipeManager(self.config)
        
        logger.info("Creating filter manager...")
        self.filter_manager = FilterManager(self.config)
        
        logger.info("Creating feature extractor...")
        self.feature_extractor = FeatureExtractor()
        
        logger.info("Creating output manager...")
        self.output_manager = OutputManager(self.config)
        
        # Initialize gestures
        gesture_config = self.config.get('gestures', {})
        self.gestures = {}
        
        # Left hand X movement
        if gesture_config.get('left_hand_x', {}).get('enabled', True):
            self.gestures['left_hand_x'] = LeftHandXMovement()
        
        # Left hand finger count state
        if gesture_config.get('left_hand_finger_count', {}).get('enabled', True):
            hysteresis_ms = gesture_config.get('left_hand_finger_count', {}).get('hysteresis_ms', 200)
            self.gestures['left_hand_finger_count'] = LeftHandFingerCountState(hysteresis_ms)
        
        # Left hand fist close event
        if gesture_config.get('left_hand_fist_close', {}).get('enabled', True):
            fist_config = gesture_config.get('left_hand_fist_close', {})
            hold_time_ms = fist_config.get('hold_time_ms', 100)
            cooldown_ms = fist_config.get('cooldown_ms', 500)
            self.gestures['left_hand_fist_close'] = LeftHandFistCloseEvent(hold_time_ms, cooldown_ms)
        
        logger.info(f"Initialized {len(self.gestures)} gestures")
        
        # Processing loop control
        self.running = False
        self.processing_thread: Optional[threading.Thread] = None
    
    def _load_config(self, config_path: str) -> dict:
        """
        Load configuration from YAML file
        
        Args:
            config_path: Path to config file
        
        Returns:
            Configuration dictionary
        """
        # Handle relative paths
        if not config_path.startswith('/'):
            # Relative to module directory
            module_dir = Path(__file__).parent
            config_path = module_dir / config_path
        
        config_path = Path(config_path)
        
        if not config_path.exists():
            logger.warning(f"Config file not found: {config_path}, using defaults")
            return {}
        
        logger.info(f"Loading config from {config_path}")
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)
    
    def start(self):
        """Start the gesture recognition processing loop"""
        if self.running:
            logger.warning("Gesture tracker already running")
            return
        
        logger.info("Starting gesture recognition...")
        self.running = True
        self.processing_thread = threading.Thread(target=self._process_loop, daemon=True)
        self.processing_thread.start()
    
    def stop(self):
        """Stop the gesture recognition processing loop"""
        if not self.running:
            return
        
        logger.info("Stopping gesture recognition...")
        self.running = False
        
        if self.processing_thread is not None:
            self.processing_thread.join(timeout=2.0)
        
        # Release resources
        self.mediapipe_manager.release()
        logger.info("Gesture tracker stopped")
    
    def _process_loop(self):
        """Main processing loop"""
        while self.running:
            try:
                # Get current timestamp
                timestamp = time.time()
                
                # 1. Get frame from MediaPipe
                image, raw_landmarks, handedness = self.mediapipe_manager.get_frame()
                
                # 2. Apply filtering
                filtered_landmarks = self.filter_manager.filter_landmarks(
                    timestamp, raw_landmarks
                )
                
                # 3. Extract features
                features = self.feature_extractor.extract(filtered_landmarks)
                
                # 4. Process each gesture
                for gesture in self.gestures.values():
                    result = gesture.process(features, timestamp)
                    if result:
                        self.output_manager.emit(result)
                
                # Small sleep to prevent CPU overload
                time.sleep(0.001)
                
            except Exception as e:
                logger.error(f"Error in processing loop: {e}")
                time.sleep(0.1)  # Longer sleep on error
    
    def on_movement(self, callback: Callable):
        """
        Register a callback for movement gestures
        
        Args:
            callback: Function to call with movement data
        """
        self.output_manager.register_callback('movement', callback)
        return callback  # Allow use as decorator
    
    def on_event(self, callback: Callable):
        """
        Register a callback for event gestures
        
        Args:
            callback: Function to call with event data
        """
        self.output_manager.register_callback('event', callback)
        return callback  # Allow use as decorator
    
    def on_state(self, callback: Callable):
        """
        Register a callback for state gestures
        
        Args:
            callback: Function to call with state data
        """
        self.output_manager.register_callback('state', callback)
        return callback  # Allow use as decorator
    
    def get_movement(self, gesture_name: str) -> float:
        """
        Get current value of a movement gesture
        
        Args:
            gesture_name: Name of the gesture
        
        Returns:
            Current value (default 0.0 if not available)
        """
        data = self.output_manager.get_latest(gesture_name)
        if data is None:
            return 0.0
        return data.get('value', 0.0)
    
    def get_state(self, gesture_name: str) -> int:
        """
        Get current value of a state gesture
        
        Args:
            gesture_name: Name of the gesture
        
        Returns:
            Current state value (default 0 if not available)
        """
        data = self.output_manager.get_latest(gesture_name)
        if data is None:
            return 0
        return data.get('value', 0)
