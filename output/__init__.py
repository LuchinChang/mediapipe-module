"""
Output management and event dispatching
"""

from .output_manager import OutputManager
from .callback_registry import CallbackRegistry
from .visualizer import GestureVisualizer, VisualizationConfig

__all__ = ['OutputManager', 'CallbackRegistry', 'GestureVisualizer', 'VisualizationConfig']