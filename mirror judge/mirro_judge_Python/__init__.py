"""
MirrorJudge - A Mystical Smart Mirror
Version: 1.0.0

A Python-based virtual smart mirror that uses AI to detect emotions
and responds with philosophical wisdom through a mystical interface.

Modules:
    - main: Main controller and application entry point
    - vision_processor: Face detection and emotion recognition
    - responses: Philosophical quote database
    - voice_output: Text-to-speech engine
    - mirror_gui: Mystical GUI interface
    - config: Configuration settings
"""

__version__ = "1.0.0"
__author__ = "MirrorJudge Team"
__description__ = "A mystical smart mirror with AI emotion detection"

# Import main components for easy access
from .main import MirrorJudge
from .vision_processor import VisionProcessor
from .responses import ResponseGenerator
from .voice_output import VoiceOutput
from .mirror_gui import MirrorGUI

__all__ = [
    'MirrorJudge',
    'VisionProcessor',
    'ResponseGenerator',
    'VoiceOutput',
    'MirrorGUI',
]
