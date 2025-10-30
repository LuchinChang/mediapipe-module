"""
MediaPipe Gesture Recognition Module

A complete gesture recognition pipeline implementing Movement, State, and Event gestures
using MediaPipe Hands tracking with One Euro Filter smoothing.
"""

from main import GestureTracker
from output import SimpleVisualizer

__version__ = "0.1.0"
__all__ = ["GestureTracker", "SimpleVisualizer"]
