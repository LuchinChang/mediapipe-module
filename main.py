"""
Main GestureTracker interface for the gesture recognition system
"""

import yaml
import logging
import threading
import time
from pathlib import Path
from typing import Optional, Callable, Dict

from common.types import Hand
from core import MediaPipeManager
from filtering import FilterManager
from features import FeatureExtractor
from gestures import (
    HandXMovement,
    HandYMovement,
    HandPinchMovement,
    HandDistanceMovement,
    HeadYMovement,
    HeadXMovement,
    HandZMovement,
    HandFingerCountState,
    HandFistCloseEvent,
    HandPinchEvent,
    EyebrowFlashEvent,
    MouthOpenEvent
)
from output import OutputManager


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class GestureTracker:
    """Main interface for the gesture recognition system"""
    
    def __init__(self, config_path: str = "config/default_config.yaml"):
        """Initialize the gesture tracker"""
        self.config = self._load_config(config_path)
        logger.info("Initializing GestureTracker...")
        
        # Initialize components
        self.mediapipe_manager = MediaPipeManager(self.config)
        self.filter_manager    = FilterManager(self.config)
        self.feature_extractor = FeatureExtractor()
        self.output_manager    = OutputManager(self.config)
        
        # Initialize gestures
        self.gestures = self._initialize_gestures()
        logger.info(f"Initialized {len(self.gestures)} gestures")
        
        # Processing loop control
        self.running = False
        self.processing_thread: Optional[threading.Thread] = None
        
        logger.info(f"Eyebrow flash config: {self.config.get('gestures', {}).get('eyebrow_flash', {})}")

    def _initialize_gestures(self) -> Dict:
        """Initialize all gesture processors based on config"""
        gestures = {}
        gesture_config = self.config.get('gestures', {})
        
        # Movement gestures
        movement_gestures = {
            'left_hand_x': HandXMovement(Hand.LEFT),
            'left_hand_y': HandYMovement(Hand.LEFT),
            'right_hand_x': HandXMovement(Hand.RIGHT),
            'right_hand_y': HandYMovement(Hand.RIGHT),
            'left_hand_z': HandZMovement(Hand.LEFT),
            'right_hand_z': HandZMovement(Hand.RIGHT),
            'left_hand_pinch': HandPinchMovement(Hand.LEFT),
            'right_hand_pinch': HandPinchMovement(Hand.RIGHT),
            'hand_distance': HandDistanceMovement(),
            'head_y': HeadYMovement(),
            'head_x': HeadXMovement(),
        }
        
        for name, gesture_class in movement_gestures.items():
            if gesture_config[name]["enabled"]:
                gestures[name] = gesture_class
        
        # State gestures
        if gesture_config['left_hand_finger_count']['enabled']:
            hysteresis = gesture_config.get('left_hand_finger_count', {}).get('hysteresis_ms', 200)
            gestures['left_hand_finger_count'] = HandFingerCountState(hand=Hand.LEFT, hysteresis_ms=hysteresis)
            
        if gesture_config['right_hand_finger_count']['enabled']:
            hysteresis = gesture_config.get('right_hand_finger_count', {}).get('hysteresis_ms', 200)
            gestures['right_hand_finger_count'] = HandFingerCountState(hand=Hand.RIGHT, hysteresis_ms=hysteresis)
        
        # Event gestures - Hand fist close
        if gesture_config["left_hand_fist_close"]["enabled"]:
            cfg = gesture_config["left_hand_fist_close"]
            gestures['left_hand_fist_close'] = HandFistCloseEvent(
                hand=Hand.LEFT,                
                hold_time_ms=cfg.get('hold_time_ms', 100),
                cooldown_ms=cfg.get('cooldown_ms', 500)
            )
        
        if gesture_config["right_hand_fist_close"]["enabled"]:
            cfg = gesture_config["right_hand_fist_close"]
            gestures['right_hand_fist_close'] = HandFistCloseEvent(
                hand=Hand.RIGHT,
                hold_time_ms=cfg.get('hold_time_ms', 100),
                cooldown_ms=cfg.get('cooldown_ms', 500)
            )
        
        # Event gestures - Hand pinch
        if gesture_config["left_hand_pinch_event"]["enabled"]:
            cfg = gesture_config["left_hand_pinch_event"]
            gestures['left_hand_pinch_event'] = HandPinchEvent(
                hand=Hand.LEFT,
                threshold=cfg.get('threshold_distance', 0.25),
                hold_time_ms=cfg.get('hold_time_ms', 100),
                cooldown_ms=cfg.get('cooldown_ms', 500)
            )
        
        if gesture_config.get('right_hand_pinch_event', {}).get('enabled', True):
            cfg = gesture_config.get('right_hand_pinch_event', {})
            gestures['right_hand_pinch_event'] = HandPinchEvent(
                hand=Hand.RIGHT,
                threshold=cfg.get('threshold_distance', 0.25),
                hold_time_ms=cfg.get('hold_time_ms', 100),
                cooldown_ms=cfg.get('cooldown_ms', 500)
            )
        
        # Event gestures - Face expressions
        if gesture_config.get('eyebrow_flash', {}).get('enabled', True):
            cfg = gesture_config.get('eyebrow_flash', {})
            gestures['eyebrow_flash'] = EyebrowFlashEvent(
                cfg.get('raise_threshold', 0.02),
                cfg.get('hold_time_ms', 100),
                cfg.get('cooldown_ms', 500)
            )
        
        if gesture_config.get('mouth_open', {}).get('enabled', True):
            cfg = gesture_config.get('mouth_open', {})
            gestures['mouth_open'] = MouthOpenEvent(
                cfg.get('open_threshold', 0.2),
                cfg.get('hold_time_ms', 100),
                cfg.get('cooldown_ms', 500)
            )
        
        return gestures
    
    def _load_config(self, config_path: str) -> dict:
        """Load configuration from YAML file"""
        if not config_path.startswith('/'):
            config_path = Path(__file__).parent / config_path
        
        config_path = Path(config_path)
        if not config_path.exists():
            logger.warning(f"Config not found: {config_path}, using defaults")
            return {}
        
        logger.info(f"Loading config from {config_path}")
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)
    
    def start(self):
        """Start the gesture recognition processing loop"""
        if self.running:
            logger.warning("Already running")
            return
        
        logger.info("Starting gesture recognition...")
        self.running = True
        self.processing_thread = threading.Thread(target=self._process_loop, daemon=True)
        self.processing_thread.start()
    
    def stop(self):
        """Stop the gesture recognition processing loop"""
        if not self.running:
            return
        
        logger.info("Stopping...")
        self.running = False
        
        if self.processing_thread:
            self.processing_thread.join(timeout=2.0)
        
        self.mediapipe_manager.release()
        logger.info("Stopped")
    
    def _process_loop(self):
        """Main processing loop"""
        while self.running:
            try:
                timestamp = time.time()
                
                # Get frame from MediaPipe
                image, raw_landmarks = self.mediapipe_manager.get_frame()
                
                # Apply filtering
                filtered_landmarks = self.filter_manager.filter_landmarks(
                    timestamp, raw_landmarks
                )
                
                # Extract features
                features = self.feature_extractor.extract_typed(filtered_landmarks)
                
                # Process each gesture
                for gesture in self.gestures.values():
                    result = gesture.process(features, timestamp)
                    if result:
                        self.output_manager.emit(result)
                
                time.sleep(0.001)
                
            except Exception as e:
                logger.error(f"Processing error: {e}")
                time.sleep(0.1)
    
    def on_movement(self, callback: Callable):
        """Register callback for movement gestures"""
        self.output_manager.register_callback('movement', callback)
        return callback
    
    def on_event(self, callback: Callable):
        """Register callback for event gestures"""
        self.output_manager.register_callback('event', callback)
        return callback
    
    def on_state(self, callback: Callable):
        """Register callback for state gestures"""
        self.output_manager.register_callback('state', callback)
        return callback
    
    def get_movement(self, gesture_name: str) -> float:
        """Get current value of a movement gesture"""
        data = self.output_manager.get_latest(gesture_name)
        return data.get('value', 0.0) if data else 0.0
    
    def get_state(self, gesture_name: str) -> int:
        """Get current value of a state gesture"""
        data = self.output_manager.get_latest(gesture_name)
        return data.get('value', 0) if data else 0