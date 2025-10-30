"""
Output management and event dispatching
"""

from .output_manager import OutputManager
from .callback_registry import CallbackRegistry
from .visualizer import SimpleVisualizer

__all__ = ['OutputManager', 'CallbackRegistry', 'SimpleVisualizer']