"""Parser for subtitle files (SRT, VTT, JSON)."""

import json
import logging
import re
from pathlib import Path
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


class SubtitleParser:
    """Parser for various subtitle formats."""
    
    # Pattern to match timestamps in SRT format: 00:00:05,440 --> 00:00:10,760
    SRT_TIMESTAMP_PATTERN = re.compile(r"\d{2}:\d{2}:\d{2}[,.]\d{3}\s*-->\s*\d{2}:\d{2}:\d{2}[,.]\d{3}")
    
    # Pattern to match VTT timestamps: 00:00:05.440 --> 00:00:10.760
    VTT_TIMESTAMP_PATTERN = re.compile(r"\d{2}:\d{2}:\d{2}\.\d{3}\s*-->\s*\d{2}:\d{2}:\d{2}\.\d{3}")
    
    # Patterns to remove: music notes, sound descriptions, etc.
    REMOVE_PATTERNS = [
        re.compile(r"\[.*?\]", re.IGNORECASE),  # [Music], [Applause], etc.
        re.compile(r"\(.*?\)", re.IGNORECASE),  # (Music), (Laughter), etc.
        re.compile(r"♪.*?♪", re.IGNORECASE),  # Music notes
        re.compile(r"<.*?>", re.IGNORECASE),  # HTML tags in VTT
    ]
    
    def parse(self, file_path: Path) -> Dict[str, any]:
        """
        Parse a subtitle file and extract text with timestamps.
        
        Args:
            file_path: Path to subtitle file
            
        Returns:
            Dictionary with 'text' (plain text) and 'segments' (list of timestamped segments)
        """
        suffix = file_path.suffix.lower()
        
        if suffix == ".srt":
            return self._parse_srt(file_path)
        elif suffix == ".vtt":
            return self._parse_vtt(file_path)
        elif suffix == ".json":
            return self._parse_json(file_path)
        else:
            # Try to auto-detect format
            return self._parse_auto(file_path)
    
    def _parse_srt(self, file_path: Path) -> Dict[str, any]:
        """Parse SRT format subtitle file."""
        content = file_path.read_text(encoding="utf-8", errors="ignore")
        segments = []
        lines = content.split("\n")
        
        i = 0
        while i < len(lines):
            line = lines[i].strip()
            
            # Skip empty lines
            if not line:
                i += 1
                continue
            
            # Check if this is a sequence number
            if line.isdigit():
                i += 1
                if i >= len(lines):
                    break
                
                # Next line should be timestamp
                timestamp_line = lines[i].strip()
                if self.SRT_TIMESTAMP_PATTERN.match(timestamp_line):
                    i += 1
                    # Collect text lines until empty line
                    text_lines = []
                    while i < len(lines) and lines[i].strip():
                        text_lines.append(lines[i].strip())
                        i += 1
                    
                    if text_lines:
                        text = " ".join(text_lines)
                        cleaned_text = self._clean_text(text)
                        if cleaned_text:
                            segments.append({
                                "timestamp": timestamp_line,
                                "text": cleaned_text
                            })
            else:
                i += 1
        
        plain_text = " ".join(seg["text"] for seg in segments)
        
        return {
            "text": plain_text,
            "segments": segments
        }
    
    def _parse_vtt(self, file_path: Path) -> Dict[str, any]:
        """Parse WebVTT format subtitle file."""
        content = file_path.read_text(encoding="utf-8", errors="ignore")
        segments = []
        lines = content.split("\n")
        
        i = 0
        # Skip VTT header
        while i < len(lines) and not self.VTT_TIMESTAMP_PATTERN.match(lines[i].strip()):
            i += 1
        
        while i < len(lines):
            line = lines[i].strip()
            
            # Check for timestamp
            if self.VTT_TIMESTAMP_PATTERN.match(line):
                timestamp_line = line
                i += 1
                
                # Collect text lines until empty line or next timestamp
                text_lines = []
                while i < len(lines):
                    next_line = lines[i].strip()
                    if not next_line:
                        break
                    if self.VTT_TIMESTAMP_PATTERN.match(next_line):
                        break
                    text_lines.append(next_line)
                    i += 1
                
                if text_lines:
                    text = " ".join(text_lines)
                    # Remove VTT formatting tags
                    text = re.sub(r"<[^>]+>", "", text)
                    cleaned_text = self._clean_text(text)
                    if cleaned_text:
                        segments.append({
                            "timestamp": timestamp_line,
                            "text": cleaned_text
                        })
            else:
                i += 1
        
        plain_text = " ".join(seg["text"] for seg in segments)
        
        return {
            "text": plain_text,
            "segments": segments
        }
    
    def _parse_json(self, file_path: Path) -> Dict[str, any]:
        """Parse JSON format subtitle file."""
        try:
            data = json.loads(file_path.read_text(encoding="utf-8"))
            segments = []
            
            # Handle different JSON structures
            if isinstance(data, list):
                for item in data:
                    if isinstance(item, dict):
                        text = item.get("text", item.get("content", ""))
                        timestamp = item.get("timestamp", item.get("start", ""))
                        if text:
                            cleaned_text = self._clean_text(text)
                            if cleaned_text:
                                segments.append({
                                    "timestamp": str(timestamp),
                                    "text": cleaned_text
                                })
            elif isinstance(data, dict):
                # Try common keys
                items = data.get("items", data.get("segments", data.get("subtitles", [])))
                for item in items:
                    text = item.get("text", item.get("content", ""))
                    timestamp = item.get("timestamp", item.get("start", ""))
                    if text:
                        cleaned_text = self._clean_text(text)
                        if cleaned_text:
                            segments.append({
                                "timestamp": str(timestamp),
                                "text": cleaned_text
                            })
            
            plain_text = " ".join(seg["text"] for seg in segments)
            
            return {
                "text": plain_text,
                "segments": segments
            }
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing JSON subtitle: {e}")
            return {"text": "", "segments": []}
    
    def _parse_auto(self, file_path: Path) -> Dict[str, any]:
        """Auto-detect format and parse."""
        content = file_path.read_text(encoding="utf-8", errors="ignore")
        
        # Check for VTT
        if "WEBVTT" in content or self.VTT_TIMESTAMP_PATTERN.search(content):
            return self._parse_vtt(file_path)
        
        # Check for SRT
        if self.SRT_TIMESTAMP_PATTERN.search(content):
            return self._parse_srt(file_path)
        
        # Try JSON
        try:
            json.loads(content)
            return self._parse_json(file_path)
        except json.JSONDecodeError:
            pass
        
        logger.warning(f"Could not auto-detect subtitle format for {file_path}")
        return {"text": "", "segments": []}
    
    def _clean_text(self, text: str) -> str:
        """Clean subtitle text by removing non-speech elements."""
        cleaned = text
        
        # Remove patterns
        for pattern in self.REMOVE_PATTERNS:
            cleaned = pattern.sub("", cleaned)
        
        # Normalize whitespace
        cleaned = re.sub(r"\s+", " ", cleaned)
        cleaned = cleaned.strip()
        
        return cleaned


