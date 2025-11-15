"""Tests for subtitle parser."""

import tempfile
from pathlib import Path

import pytest

from svt_assistant.subtitles_parser import SubtitleParser


def test_parse_srt():
    """Test parsing SRT format."""
    parser = SubtitleParser()
    
    srt_content = """1
00:00:05,440 --> 00:00:10,760
Topptjänsteman spred uppgifter om
Sveriges strategi i Natoprocessen

2
00:00:11,720 --> 00:00:15,960
Att man sitter i loungen på Arlanda
och gör det där via högtalartelefon
"""
    
    with tempfile.NamedTemporaryFile(mode="w", suffix=".srt", delete=False) as f:
        f.write(srt_content)
        temp_path = Path(f.name)
    
    try:
        result = parser.parse(temp_path)
        
        assert "text" in result
        assert "segments" in result
        assert len(result["segments"]) == 2
        assert "Topptjänsteman" in result["text"]
        assert "Natoprocessen" in result["text"]
    finally:
        temp_path.unlink()


def test_parse_vtt():
    """Test parsing VTT format."""
    parser = SubtitleParser()
    
    vtt_content = """WEBVTT

00:00:05.440 --> 00:00:10.760
Topptjänsteman spred uppgifter om
Sveriges strategi i Natoprocessen

00:00:11.720 --> 00:00:15.960
Att man sitter i loungen på Arlanda
"""
    
    with tempfile.NamedTemporaryFile(mode="w", suffix=".vtt", delete=False) as f:
        f.write(vtt_content)
        temp_path = Path(f.name)
    
    try:
        result = parser.parse(temp_path)
        
        assert "text" in result
        assert len(result["segments"]) == 2
    finally:
        temp_path.unlink()


def test_clean_text():
    """Test text cleaning removes non-speech elements."""
    parser = SubtitleParser()
    
    text_with_noise = "Hello [Music] world (Applause) ♪ music ♪"
    cleaned = parser._clean_text(text_with_noise)
    
    assert "[Music]" not in cleaned
    assert "(Applause)" not in cleaned
    assert "♪" not in cleaned
    assert "Hello" in cleaned
    assert "world" in cleaned


