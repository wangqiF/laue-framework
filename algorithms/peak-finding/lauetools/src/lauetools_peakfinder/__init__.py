"""lauetools_peakfinder —— 从 LaueTools 3.2.22 剥离的独立寻峰组件。"""
from .adapter import LaueToolsPeakFinderAdapter, PeakFinder
from .api import find_peaks, find_peaks_in_file
from .config import PeakFinderConfig
from .models import (
    Peak, PeakList, UNCERTAINTY_UNAVAILABLE,
    UPSTREAM_NATIVE_CANDIDATE_COLUMNS, UPSTREAM_TABLE_COLUMNS,
)

__version__ = "0.1.0"
__all__ = [
    "find_peaks",
    "find_peaks_in_file",
    "PeakFinderConfig",
    "Peak",
    "PeakList",
    "PeakFinder",
    "LaueToolsPeakFinderAdapter",
    "UPSTREAM_TABLE_COLUMNS",
    "UPSTREAM_NATIVE_CANDIDATE_COLUMNS",
    "UNCERTAINTY_UNAVAILABLE",
    "__version__",
]
