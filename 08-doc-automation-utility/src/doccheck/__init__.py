"""doccheck: Documentation link scanner, heading validator, and CSV table converter."""

from .csv_converter import CSVConversionError, convert_csv
from .models import Finding, ScanReport
from .scanner import scan_paths

__version__ = "0.1.0"

__all__ = [
    "__version__",
    "CSVConversionError",
    "Finding",
    "ScanReport",
    "convert_csv",
    "scan_paths",
]
