"""
One Euro Filter implementation for signal smoothing

Based on: Casiez, G., Roussel, N. and Vogel, D. (2012)
1€ Filter: A Simple Speed-based Low-pass Filter
"""

import math
from typing import Optional


class LowPassFilter:
    """Simple low-pass filter"""
    
    def __init__(self, alpha: float):
        self.alpha = alpha
        self.y = None
        self.s = None
    
    def filter(self, value: float, alpha: Optional[float] = None) -> float:
        if alpha is not None:
            self.alpha = alpha
        
        if self.y is None:
            self.s = value
            self.y = value
        else:
            self.s = self.alpha * value + (1.0 - self.alpha) * self.s
        
        return self.s


class OneEuroFilter:
    """
    One Euro Filter for smooth tracking with minimal lag
    
    The filter adapts its smoothing based on the speed of movement:
    - Fast movements get less smoothing (more responsive)
    - Slow movements get more smoothing (less jitter)
    """
    
    def __init__(self, min_cutoff: float = 1.0, beta: float = 0.007, d_cutoff: float = 1.0):
        """
        Initialize One Euro Filter
        
        Args:
            min_cutoff: Minimum cutoff frequency (Hz). Lower = more smoothing
            beta: Speed coefficient. Higher = more reactive to speed changes
            d_cutoff: Cutoff frequency for derivative
        """
        self.min_cutoff = min_cutoff
        self.beta = beta
        self.d_cutoff = d_cutoff
        
        self.x_filter = LowPassFilter(self._alpha(min_cutoff))
        self.dx_filter = LowPassFilter(self._alpha(d_cutoff))
        
        self.last_time: Optional[float] = None
    
    def _alpha(self, cutoff: float) -> float:
        """Calculate smoothing factor from cutoff frequency"""
        te = 1.0 / 30.0  # Assume 30 fps if we don't have timing info
        tau = 1.0 / (2 * math.pi * cutoff)
        return 1.0 / (1.0 + tau / te)
    
    def __call__(self, timestamp: float, value: float) -> float:
        """
        Filter a value
        
        Args:
            timestamp: Current timestamp in seconds
            value: Raw value to filter
            
        Returns:
            Filtered value
        """
        # Calculate time delta
        if self.last_time is not None:
            te = timestamp - self.last_time
        else:
            te = 1.0 / 30.0  # Default to 30 fps
        
        self.last_time = timestamp
        
        # Calculate derivative
        if self.x_filter.y is not None:
            dx = (value - self.x_filter.y) / te
        else:
            dx = 0.0
        
        # Filter derivative
        edx = self.dx_filter.filter(dx, self._alpha(self.d_cutoff))
        
        # Calculate adaptive cutoff
        cutoff = self.min_cutoff + self.beta * abs(edx)
        
        # Filter value
        return self.x_filter.filter(value, self._alpha(cutoff))
