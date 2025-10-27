"""
Feature Extractor - Main coordinator for feature extraction
"""

from typing import Optional, Dict
from .hand_features import HandFeatures


class FeatureExtractor:
    """
    Main coordinator for feature extraction
    """
    
    def __init__(self):
        """Initialize feature extractor"""
        self.hand_features = HandFeatures()
    
    def extract(self, filtered_landmarks: Optional[Dict]) -> Dict:
        """
        Extract all features from filtered landmarks
        
        Args:
            filtered_landmarks: Dictionary with format:
                {'left_hand': [(x, y, z), ...] or None}
        
        Returns:
            Dictionary with all extracted features
        """
        return self.hand_features.extract(filtered_landmarks)
