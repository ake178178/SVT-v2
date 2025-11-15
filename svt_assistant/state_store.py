"""State store for tracking processed dates."""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional, Set

from .config import config

logger = logging.getLogger(__name__)


class StateStore:
    """Simple state store using JSON file to track processed dates."""
    
    def __init__(self, state_file: Optional[Path] = None):
        if state_file is None:
            state_file = config.STATE_DIR / "processed_dates.json"
        self.state_file = state_file
        self._ensure_file_exists()
    
    def _ensure_file_exists(self) -> None:
        """Ensure state file exists."""
        if not self.state_file.exists():
            self.state_file.write_text(json.dumps({"processed_dates": []}), encoding="utf-8")
    
    def is_processed(self, date: str) -> bool:
        """
        Check if a date has been processed.
        
        Args:
            date: Date string (YYYY-MM-DD)
            
        Returns:
            True if date has been processed
        """
        try:
            data = json.loads(self.state_file.read_text(encoding="utf-8"))
            processed_dates = set(data.get("processed_dates", []))
            return date in processed_dates
        except Exception as e:
            logger.error(f"Error reading state: {e}")
            return False
    
    def mark_processed(self, date: str) -> None:
        """
        Mark a date as processed.
        
        Args:
            date: Date string (YYYY-MM-DD)
        """
        try:
            data = json.loads(self.state_file.read_text(encoding="utf-8"))
            processed_dates = set(data.get("processed_dates", []))
            processed_dates.add(date)
            data["processed_dates"] = sorted(list(processed_dates))
            
            self.state_file.write_text(
                json.dumps(data, indent=2),
                encoding="utf-8"
            )
            logger.info(f"Marked {date} as processed")
        except Exception as e:
            logger.error(f"Error writing state: {e}")
    
    def get_processed_dates(self) -> Set[str]:
        """Get all processed dates."""
        try:
            data = json.loads(self.state_file.read_text(encoding="utf-8"))
            return set(data.get("processed_dates", []))
        except Exception as e:
            logger.error(f"Error reading state: {e}")
            return set()


