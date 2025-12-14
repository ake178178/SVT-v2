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
        Tries to find today's latest episode by parsing JSON data from the page.
        
        Args:
            rapport_url: URL to the Rapport program page
            
        Returns:
            URL to the latest episode video, or None if not found
        """
        try:
            # If URL is a specific video page, try to get the program list page instead
            if "/video/" in rapport_url:
                # Extract program name and try program list page
                if "/rapport" in rapport_url:
                    rapport_url = "https://www.svtplay.se/rapport"
                    logger.info(f"Switching to program list page: {rapport_url}")
            
            logger.info(f"Fetching Rapport page: {rapport_url}")
            response = self.session.get(rapport_url, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, "html.parser")
            
            # Method 1: Parse JSON data to find today's latest episode
            scripts = soup.find_all("script", type="application/json")
            episode_date = None
            for script in scripts:
                try:
                    import json
                    data = json.loads(script.string)
                    if isinstance(data, dict):
                        # Try to find today's latest episode from JSON
                        today_episode = self._find_today_latest_episode(data)
                        if today_episode:
                            return today_episode
                        # Also try to extract date from current page's JSON
                        episode_date = self._extract_date_from_json(data)
                except (json.JSONDecodeError, AttributeError):
                    continue
            
            # Method 2: Look for video links in the page (for program list pages)
            video_links = soup.find_all("a", href=re.compile(r"/video/[^/]+.*rapport"))
            if video_links:
                # Get the first video link (usually the latest)
                href = video_links[0].get("href")
                if href:
                    # Remove query parameters and anchor
                    href = href.split("?")[0].split("#")[0]
                    full_url = urljoin(self.base_url, href)
                    # Use date from JSON if found, otherwise try page extraction
                    date_info = episode_date or self._extract_date_from_page(soup)
                    today = datetime.now().strftime("%Y-%m-%d")
                    if date_info:
                        logger.info(f"Found episode URL: 日期 {date_info} (处理日期: {today}) - {full_url}")
                    else:
                        logger.info(f"Found episode URL: 处理日期 {today} - {full_url}")
                    return full_url
            
            # Method 2b: Fallback for single video pages
            video_link = soup.find("a", href=re.compile(r"/video/[^/]+"))
            if video_link:
                href = video_link.get("href")
                if href:
                    # Remove anchor/fragment from URL
                    href = href.split("#")[0]
                    full_url = urljoin(self.base_url, href)
                    # Use date from JSON if found, otherwise try page extraction
                    date_info = episode_date or self._extract_date_from_page(soup)
                    today = datetime.now().strftime("%Y-%m-%d")
                    if date_info:
                        logger.info(f"Found episode URL: 日期 {date_info} (处理日期: {today}) - {full_url}")
                    else:
                        logger.info(f"Found episode URL: 处理日期 {today} - {full_url}")
                    return full_url
            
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
    
    def _find_today_latest_episode(self, data: dict) -> Optional[str]:
        """
        Find today's latest episode from JSON data structure.
        SVT lists episodes in reverse chronological order, so the first one is usually the latest.
        
        Args:
            data: JSON data from the page
            
        Returns:
            URL to today's latest episode, or None if not found
        """
        from datetime import datetime
        
        episodes = []
        
        # Recursively search for episode items in the JSON structure
        def extract_episodes(obj, depth=0):
            if depth > 15:  # Prevent infinite recursion
                return
            if isinstance(obj, dict):
                # Check if this is an episode item (Teaser with Episode inside)
                if "item" in obj and isinstance(obj["item"], dict):
                    item = obj["item"]
                    if item.get("__typename") == "Episode" and "urls" in item:
                        urls = item.get("urls", {})
                        svtplay_url = urls.get("svtplay", "")
                        heading = obj.get("heading", "")
                        
                        if svtplay_url and "/video/" in svtplay_url:
                            # Extract date from heading or validFromFormatted
                            date_str = heading or item.get("validFromFormatted", "")
                            episodes.append({
                                "url": svtplay_url,
                                "heading": heading,
                                "date_str": date_str,
                                "item": item
                            })
                            # Don't return, continue to find more episodes
                
                # Recursively search in nested structures (but skip large objects)
                for key, value in obj.items():
                    if key not in ["analytics", "images"]:  # Allow __typename
                        if isinstance(value, (dict, list)):
                            extract_episodes(value, depth + 1)
                            
            elif isinstance(obj, list):
                for item in obj:
                    extract_episodes(item, depth + 1)
        
        extract_episodes(data)
        
        if not episodes:
            return None
        
        # SVT lists episodes in reverse chronological order (newest first)
        # So the first episode should be the latest
        latest = episodes[0]
        full_url = urljoin(self.base_url, latest["url"])
        
        # Extract and display date information
        date_str = latest.get("date_str", "")
        today = datetime.now()
        today_date_str = today.strftime("%d %b").lower()  # e.g., "13 dec"
        
        # Check if episode is from today
        is_today = False
        if date_str:
            date_lower = date_str.lower()
            # Check if today's date appears in the date string
            # Format examples: "Tor 13 dec 08:30", "13 dec", etc.
            day_str = str(today.day)
            month_abbr = today.strftime("%b").lower()[:3]  # "dec"
            if day_str in date_lower and month_abbr in date_lower:
                is_today = True
        
        # Log with date information
        today_str = today.strftime("%Y-%m-%d")
        if is_today:
            logger.info(f"Found today's latest episode: {date_str} (处理日期: {today_str}) - {full_url}")
        else:
            if date_str:
                logger.info(f"Found latest episode: {date_str} (处理日期: {today_str}) - {full_url}")
                logger.warning(f"注意: 此episode可能不是今天的新闻 (今天: {today_str})")
            else:
                logger.info(f"Found latest episode: 处理日期 {today_str} - {full_url}")
        
        return full_url
    
    def _extract_date_from_json(self, data: dict) -> Optional[str]:
        """
        Extract date information from JSON data (for current video page).
        
        Args:
            data: JSON data from the page
            
        Returns:
            Date string if found, None otherwise
        """
        def find_date_in_json(obj, depth=0):
            if depth > 10:
                return None
            if isinstance(obj, dict):
                # Look for date-related fields
                for key in ["validFromFormatted", "validFrom", "date", "publishedAt", "heading"]:
                    if key in obj:
                        value = obj[key]
                        if isinstance(value, str) and value:
                            # Check if it looks like a date
                            import re
                            if re.search(r'\d{1,2}\s+(jan|feb|mar|apr|maj|jun|jul|aug|sep|okt|nov|dec)', value, re.I):
                                return value
                # Recursively search
                for value in obj.values():
                    if isinstance(value, (dict, list)):
                        result = find_date_in_json(value, depth + 1)
                        if result:
                            return result
            elif isinstance(obj, list):
                for item in obj:
                    result = find_date_in_json(item, depth + 1)
                    if result:
                        return result
            return None
        
        return find_date_in_json(data)
    
    def _extract_date_from_page(self, soup: BeautifulSoup) -> Optional[str]:
        """
        Extract date information from the page HTML.
        
        Args:
            soup: BeautifulSoup object of the page
            
        Returns:
            Date string if found, None otherwise
        """
        try:
            # Try to find date in page title or meta description
            title = soup.find("title")
            if title and title.string:
                title_text = title.string
                # Look for date patterns like "13 dec", "13 december", etc.
                import re
                date_pattern = r'\d{1,2}\s+(jan|feb|mar|apr|maj|jun|jul|aug|sep|okt|nov|dec)'
                match = re.search(date_pattern, title_text, re.IGNORECASE)
                if match:
                    return match.group(0)
            
            # Try meta description
            meta_desc = soup.find("meta", property="og:description")
            if meta_desc and meta_desc.get("content"):
                desc = meta_desc.get("content")
                import re
                date_pattern = r'\d{1,2}\s+(jan|feb|mar|apr|maj|jun|jul|aug|sep|okt|nov|dec)'
                match = re.search(date_pattern, desc, re.IGNORECASE)
                if match:
                    return match.group(0)
        except Exception as e:
            logger.debug(f"Error extracting date from page: {e}")
        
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


