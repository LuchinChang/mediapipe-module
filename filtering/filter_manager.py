"""
Filter Manager - Orchestrates filtering for all landmarks
"""
import logging
from typing import Optional, Dict, List, Tuple
from .one_euro_filter import OneEuroFilter

logger = logging.getLogger(__name__)

class FilterManager:
    """Manages One Euro Filter instances for hand and face landmarks"""
    
    def __init__(self, config: Optional[dict] = None):
        """Initialize filter manager"""
        if config is None:
            config = {}
        
        filter_config = config.get('filtering', {})
        self.enabled = filter_config.get('enabled', True)
        
        if not self.enabled:
            logger.info("Filtering disabled")
            return
        
        # Get One Euro Filter parameters
        one_euro_config = filter_config.get('one_euro', {})
        self.min_cutoff = one_euro_config.get('min_cutoff', 1.0)
        self.beta = one_euro_config.get('beta', 0.007)
        self.d_cutoff = one_euro_config.get('d_cutoff', 1.0)
        
        # Create filters
        logger.info("Creating filters: left hand (63), right hand (63), face (1404)")
        self.left_hand_filters = self._create_filters(21)   # 21 landmarks
        self.right_hand_filters = self._create_filters(21)  # 21 landmarks
        self.face_filters = self._create_filters(468)       # 468 landmarks
    
    def _create_filters(self, num_landmarks: int) -> List[List[OneEuroFilter]]:
        """Create One Euro Filter instances for landmarks"""
        filters = []
        for _ in range(num_landmarks):
            landmark_filters = [
                OneEuroFilter(self.min_cutoff, self.beta, self.d_cutoff),  # x
                OneEuroFilter(self.min_cutoff, self.beta, self.d_cutoff),  # y
                OneEuroFilter(self.min_cutoff, self.beta, self.d_cutoff)   # z
            ]
            filters.append(landmark_filters)
        return filters
    
    def filter_landmarks(self, 
                        timestamp: float,
                        raw_landmarks: Optional[Dict]) -> Optional[Dict]:
        """
        Apply filtering to all landmarks
        
        Args:
            timestamp: Current timestamp in seconds
            raw_landmarks: {
                'left_hand': [(x, y, z), ...] or None,
                'right_hand': [(x, y, z), ...] or None,
                'face': [(x, y, z), ...] or None
            }
        
        Returns:
            Filtered landmarks in same format
        """
        if raw_landmarks is None:
            return None
        
        if not self.enabled:
            return raw_landmarks
        
        filtered = {
            'left_hand': None,
            'right_hand': None,
            'face': None
        }
        
        # Filter left hand
        if raw_landmarks.get('left_hand'):
            filtered['left_hand'] = self._filter_landmarks_list(
                raw_landmarks['left_hand'],
                self.left_hand_filters,
                timestamp
            )
        
        # Filter right hand
        if raw_landmarks.get('right_hand'):
            filtered['right_hand'] = self._filter_landmarks_list(
                raw_landmarks['right_hand'],
                self.right_hand_filters,
                timestamp
            )
        
        # Filter face
        if raw_landmarks.get('face'):
            filtered['face'] = self._filter_landmarks_list(
                raw_landmarks['face'],
                self.face_filters,
                timestamp
            )
        
        return filtered
    
    def _filter_landmarks_list(self,
                              landmarks: List[Tuple[float, float, float]],
                              filters: List[List[OneEuroFilter]],
                              timestamp: float) -> List[Tuple[float, float, float]]:
        """Apply filters to a list of landmarks"""
        filtered = []
        for i, (x, y, z) in enumerate(landmarks):
            x_filtered = filters[i][0](timestamp, x)
            y_filtered = filters[i][1](timestamp, y)
            z_filtered = filters[i][2](timestamp, z)
            filtered.append((x_filtered, y_filtered, z_filtered))
        return filtered