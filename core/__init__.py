"""
Core components for the gesture recognition system
"""

from .mediapipe_interface import MediaPipeManager
from .camera_input import CameraInput

__all__ = ["MediaPipeManager", "CameraInput"]
