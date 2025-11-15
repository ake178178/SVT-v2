"""SVT Play client for scraping and downloading subtitles."""

import logging
import re
import subprocess
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Optional, Tuple
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

from .config import config

logger = logging.getLogger(__name__)


class SVTClient:
    """Client for interacting with SVT Play to find and download subtitles."""
    
    def __init__(self):
        self.base_url = "https://www.svtplay.se"
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
        })
    
    def find_latest_episode_url(self, rapport_url: str) -> Optional[str]:
        """
        Find the latest daily episode URL from the Rapport page.
        
        Args:
            rapport_url: URL to the Rapport program page
            
        Returns:
            URL to the latest episode video, or None if not found
        """
        try:
            logger.info(f"Fetching Rapport page: {rapport_url}")
            response = self.session.get(rapport_url, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, "html.parser")
            
            # Try to find the latest episode link
            # SVT Play structure: look for video links in the page
            # Common patterns: data-video-id, href to /video/...
            
            # Method 1: Look for the main video player (current episode)
            video_link = soup.find("a", href=re.compile(r"/video/[^/]+"))
            if video_link:
                href = video_link.get("href")
                if href:
                    full_url = urljoin(self.base_url, href)
                    logger.info(f"Found episode URL: {full_url}")
                    return full_url
            
            # Method 2: Look for data attributes or script tags with video info
            scripts = soup.find_all("script", type="application/json")
            for script in scripts:
                try:
                    import json
                    data = json.loads(script.string)
                    # Look for video URLs in the JSON data
                    if isinstance(data, dict):
                        video_url = self._extract_video_url_from_json(data)
                        if video_url:
                            return video_url
                except (json.JSONDecodeError, AttributeError):
                    continue
            
            # Method 3: Look for meta tags or structured data
            meta_video = soup.find("meta", property="og:video:url")
            if meta_video:
                url = meta_video.get("content")
                if url:
                    logger.info(f"Found episode URL from meta: {url}")
                    return url
            
            logger.warning("Could not find latest episode URL")
            return None
            
        except requests.RequestException as e:
            logger.error(f"Error fetching Rapport page: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error finding episode: {e}")
            return None
    
    def _extract_video_url_from_json(self, data: dict) -> Optional[str]:
        """Recursively search JSON data for video URLs."""
        if isinstance(data, dict):
            for key, value in data.items():
                if key in ("url", "videoUrl", "href") and isinstance(value, str) and "/video/" in value:
                    return urljoin(self.base_url, value)
                if isinstance(value, (dict, list)):
                    result = self._extract_video_url_from_json(value)
                    if result:
                        return result
        elif isinstance(data, list):
            for item in data:
                result = self._extract_video_url_from_json(item)
                if result:
                    return result
        return None
    
    def download_subtitles(self, video_url: str, output_path: Optional[Path] = None) -> Optional[Path]:
        """
        Download subtitles for a video using svtplay-dl.
        
        Args:
            video_url: URL to the SVT Play video
            output_path: Optional path to save subtitle file. If None, uses default location.
            
        Returns:
            Path to downloaded subtitle file, or None if download failed
        """
        try:
            # Use svtplay-dl to download subtitles
            if output_path is None:
                date_str = datetime.now().strftime("%Y-%m-%d")
                output_path = config.SUBTITLES_DIR / f"{date_str}.srt"
            
            # Create temporary directory for svtplay-dl output
            with tempfile.TemporaryDirectory() as tmpdir:
                # Use python3 -m svtplay_dl to ensure correct Python environment
                cmd = [
                    "python3", "-m", "svtplay_dl",
                    "-S",  # Download subtitles
                    "--force-subtitle",  # Only subtitles, no video
                    "--output", tmpdir,
                    video_url
                ]
                
                logger.info(f"Downloading subtitles for: {video_url}")
                result = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=180
                )
                
                if result.returncode != 0:
                    logger.error(f"svtplay-dl failed: {result.stderr}")
                    return None
                
                # Find the downloaded subtitle file
                tmp_path = Path(tmpdir)
                subtitle_files = list(tmp_path.rglob("*.srt")) + \
                               list(tmp_path.rglob("*.vtt")) + \
                               list(tmp_path.rglob("*.ass"))
                
                if not subtitle_files:
                    logger.error("No subtitle files found after download")
                    return None
                
                # Use the first subtitle file found
                downloaded_file = subtitle_files[0]
                
                # Copy to final location
                import shutil
                shutil.copy2(downloaded_file, output_path)
                logger.info(f"Subtitles saved to: {output_path}")
                
                return output_path
                
        except subprocess.TimeoutExpired:
            logger.error("Subtitle download timed out")
            return None
        except FileNotFoundError:
            logger.error("svtplay-dl not found. Please install it: pip install svtplay-dl")
            return None
        except Exception as e:
            logger.error(f"Error downloading subtitles: {e}")
            return None
    
    def get_latest_episode_subtitles(self) -> Optional[Tuple[str, Path]]:
        """
        Get the latest episode and download its subtitles.
        
        Returns:
            Tuple of (episode_url, subtitle_path) or None if failed
        """
        episode_url = self.find_latest_episode_url(config.SVT_RAPPORT_URL)
        if not episode_url:
            logger.warning("Could not find latest episode")
            return None
        
        subtitle_path = self.download_subtitles(episode_url)
        if not subtitle_path:
            logger.warning("Could not download subtitles")
            return None
        
        return (episode_url, subtitle_path)


