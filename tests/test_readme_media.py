"""Tests for README media content including the AutoSwarm 60-second launch film."""

import re
from pathlib import Path


def test_readme_contains_launch_film_video():
    """Test that README.md contains the AutoSwarm 60-second launch film video.
    
    The video should be embedded as a GitHub-native video attachment for inline playback.
    Expected video URLs from the issue:
    - https://github.com/user-attachments/assets/09e48e6b-dda2-4b1e-ac7f-d834a1ad856d
    - https://github.com/user-attachments/assets/4f6ee896-5f25-4c49-bce2-d5351f78521d
    - https://github.com/user-attachments/assets/89a077a9-168e-441f-8aac-48de321aa968
    """
    readme_path = Path(__file__).parent.parent / "README.md"
    content = readme_path.read_text(encoding="utf-8")
    
    # Check for the launch film video URLs
    expected_urls = [
        "https://github.com/user-attachments/assets/09e48e6b-dda2-4b1e-ac7f-d834a1ad856d",
        "https://github.com/user-attachments/assets/4f6ee896-5f25-4c49-bce2-d5351f78521d",
        "https://github.com/user-attachments/assets/89a077a9-168e-441f-8aac-48de321aa968",
    ]
    
    for url in expected_urls:
        assert url in content, f"Launch film video URL not found in README.md: {url}"


def test_readme_zh_cn_contains_launch_film_video():
    """Test that README.zh-CN.md contains the AutoSwarm 60-second launch film video.
    
    The video should be embedded as a GitHub-native video attachment for inline playback.
    Expected video URLs from the issue:
    - https://github.com/user-attachments/assets/09e48e6b-dda2-4b1e-ac7f-d834a1ad856d
    - https://github.com/user-attachments/assets/4f6ee896-5f25-4c49-bce2-d5351f78521d
    - https://github.com/user-attachments/assets/89a077a9-168e-441f-8aac-48de321aa968
    """
    readme_path = Path(__file__).parent.parent / "README.zh-CN.md"
    content = readme_path.read_text(encoding="utf-8")
    
    # Check for the launch film video URLs
    expected_urls = [
        "https://github.com/user-attachments/assets/09e48e6b-dda2-4b1e-ac7f-d834a1ad856d",
        "https://github.com/user-attachments/assets/4f6ee896-5f25-4c49-bce2-d5351f78521d",
        "https://github.com/user-attachments/assets/89a077a9-168e-441f-8aac-48de321aa968",
    ]
    
    for url in expected_urls:
        assert url in content, f"Launch film video URL not found in README.zh-CN.md: {url}"


def test_readme_has_video_section_with_launch_film():
    """Test that README.md has a proper video section for the launch film.
    
    The video should be in a centered div with appropriate comment marker.
    """
    readme_path = Path(__file__).parent.parent / "README.md"
    content = readme_path.read_text(encoding="utf-8")
    
    # Check for video section structure
    assert '<div align="center">' in content, "README.md should have a centered div for video"
    
    # Check for GitHub-native video attachment comment pattern
    assert "autoswarm-readme-launch-film" in content, \
        "README.md should have the launch film marker comment"


def test_readme_zh_cn_has_video_section_with_launch_film():
    """Test that README.zh-CN.md has a proper video section for the launch film.
    
    The video should be in a centered div with appropriate comment marker.
    """
    readme_path = Path(__file__).parent.parent / "README.zh-CN.md"
    content = readme_path.read_text(encoding="utf-8")
    
    # Check for GitHub-native video attachment comment pattern
    assert "autoswarm-readme-launch-film" in content, \
        "README.zh-CN.md should have the launch film marker comment"


def test_readme_video_urls_are_valid_github_attachments():
    """Test that all video URLs in READMEs are valid GitHub attachment URLs.
    
    GitHub-native video attachments follow the pattern:
    https://github.com/user-attachments/assets/<uuid>
    """
    readme_path = Path(__file__).parent.parent / "README.md"
    content = readme_path.read_text(encoding="utf-8")
    
    # Find all GitHub attachment URLs
    attachment_pattern = r'https://github\.com/user-attachments/assets/[a-f0-9-]+'
    urls = re.findall(attachment_pattern, content)
    
    # Verify they are valid UUIDs (standard format: 8-4-4-4-12 hex digits)
    uuid_pattern = r'[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}'
    for url in urls:
        match = re.search(uuid_pattern, url)
        assert match, f"URL does not contain valid UUID: {url}"
