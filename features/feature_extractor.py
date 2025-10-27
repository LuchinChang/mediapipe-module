"""
Feature Extractor - Main coordinator for feature extraction
"""
from typing import Optional, Dict
from .hand_features import HandFeatures
from .head_features import HeadFeatures

class FeatureExtractor:
    """Main coordinator for feature extraction"""
    
    def __init__(self):
        self.hand_features = HandFeatures()
        self.head_features = HeadFeatures()
    
    def extract(self, filtered_landmarks: Optional[Dict]) -> Dict:
        """
        Extract all features from filtered landmarks
        
        Args:
            filtered_landmarks: {
                'left_hand': [...] or None,
                'right_hand': [...] or None,
                'face': [...] or None
            }
        
        Returns:
            Combined feature dictionary
        """
        features = self.hand_features.extract(filtered_landmarks)
        head_features = self.head_features.extract(filtered_landmarks)
        features.update(head_features)
        return features