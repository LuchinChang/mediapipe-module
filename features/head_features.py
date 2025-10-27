"""
Head/face feature extraction from MediaPipe face mesh landmarks
"""
import logging
from typing import Optional, Dict, List, Tuple

logger = logging.getLogger(__name__)

class HeadFeatures:
    """Extract head position features from face mesh"""
    
    # Key face landmarks for head position
    NOSE_TIP = 1
    FOREHEAD = 10
    CHIN = 152
    LEFT_EYE = 33
    RIGHT_EYE = 263
    
    def __init__(self):
        """Initialize head features extractor"""
        pass
    
    def extract(self, filtered_landmarks: Optional[Dict]) -> Dict:
        """
        Extract head position features
        
        Args:
            filtered_landmarks: {'face': [(x, y, z), ...] or None}
        
        Returns:
            Dictionary with head features:
            {
                'head_x': float (0-1),
                'head_y': float (0-1),
                'head_visible': bool
            }
        """
        features = {
            'head_x': 0.5,  # Default center
            'head_y': 0.5,
            'head_visible': False
        }
        
        if filtered_landmarks is None:
            return features
        
        face = filtered_landmarks.get('face')
        
        if face is None or len(face) < 468:  # Face mesh has 468 landmarks
            return features
        
        features['head_visible'] = True
        
        # Use nose tip as primary head position reference
        nose = face[self.NOSE_TIP]
        features['head_x'] = nose[0]
        features['head_y'] = nose[1]
        
        return features