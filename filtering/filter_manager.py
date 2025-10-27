"""
Filter Manager - Orchestrates filtering for all hand landmarks
"""

import logging
from typing import Optional, Dict, List, Tuple
from .one_euro_filter import OneEuroFilter

logger = logging.getLogger(__name__)


class FilterManager:
    """
    Manages One Euro Filter instances for all hand landmarks
    """
    
    def __init__(self, config: Optional[dict] = None):
        """
        Initialize filter manager
        
        Args:
            config: Configuration dictionary with filtering settings
        """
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
        
        # Create filters for left hand
        # 21 landmarks × 3 coordinates (x, y, z) = 63 filters
        logger.info("Creating One Euro Filters (63 filters for left hand)")
        self.left_hand_filters = self._create_landmark_filters()
    
    def _create_landmark_filters(self) -> List[List[OneEuroFilter]]:
        """
        Create One Euro Filter instances for all landmarks
        
        Returns:
            List of 21 landmarks, each with 3 filters (x, y, z)
        """
        filters = []
        for _ in range(21):  # 21 landmarks per hand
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
            raw_landmarks: Dictionary with format:
                {'left_hand': [(x, y, z), ...] or None}
        
        Returns:
            Filtered landmarks in same format, or None if input is None
        """
        if raw_landmarks is None:
            return None
        
        if not self.enabled:
            return raw_landmarks
        
        filtered = {'left_hand': None}
        
        # Filter left hand if present
        if raw_landmarks.get('left_hand') is not None:
            left_landmarks = raw_landmarks['left_hand']
            filtered_left = []
            
            for i, (x, y, z) in enumerate(left_landmarks):
                # Apply filters to each coordinate
                x_filtered = self.left_hand_filters[i][0](timestamp, x)
                y_filtered = self.left_hand_filters[i][1](timestamp, y)
                z_filtered = self.left_hand_filters[i][2](timestamp, z)
                
                filtered_left.append((x_filtered, y_filtered, z_filtered))
            
            filtered['left_hand'] = filtered_left
        
        return filtered
