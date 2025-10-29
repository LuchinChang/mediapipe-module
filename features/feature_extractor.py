"""
Feature Extractor - Main coordinator for feature extraction
"""
from typing import Optional, Dict
from dataclasses import dataclass
from .hand_features import HandFeatures
from .head_features import HeadFeatures
from common.types import AllFeatureData


class FeatureExtractor:
    """Main coordinator for feature extraction"""
    
    def __init__(self):
        self.hand_features = HandFeatures()
        self.head_features = HeadFeatures()
    
    def extract(self, filtered_landmarks: Optional[Dict]) -> Dict:
        """Extract all features (returns dict for backward compatibility)"""
        features = self.extract_typed(filtered_landmarks)
        return features.to_dict()
    
    def extract_typed(self, filtered_landmarks: Optional[Dict]) -> AllFeatureData:
        """Extract all features with type safety"""
        return AllFeatureData(
            hands=self.hand_features.extract_typed(filtered_landmarks),
            head=self.head_features.extract_typed(filtered_landmarks)
        )