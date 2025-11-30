"""
Configuration file for MirrorJudge
Contains all system settings and parameters
"""

# Camera Settings
CAMERA_INDEX = 0  # Default webcam
FRAME_WIDTH = 1280
FRAME_HEIGHT = 720
FPS = 30

# Emotion Detection Settings
EMOTION_DETECTION_INTERVAL = 0.3  # seconds between emotion checks
EMOTION_SMOOTHING_FRAMES = 8  # number of frames to average for stable detection
CONFIDENCE_THRESHOLD = 0.3  # minimum confidence for emotion detection (lower for more responses)

# Hybrid Emotion Fusion Settings
HYBRID_ENABLED = True  # Enable hybrid DeepFace + custom Keras fusion
HYBRID_FUSION_MODE = "weighted"  # options: 'weighted', 'agreement', 'dynamic'
HYBRID_WEIGHT_PRETRAINED = 0.7  # weight for pretrained (DeepFace) in weighted/dynamic
HYBRID_CONF_THRESHOLD = 0.55  # threshold for switching to custom in dynamic
CUSTOM_MODEL_PATH = "models/fer_mobilenetv2_compact.h5"  # saved Keras model path

# GUI Settings
WINDOW_TITLE = "MirrorJudge"
FULLSCREEN = True
MIRROR_FRAME_COLOR = "#D4AF37"  # Gold color for mirror frame
MIRROR_GLOW_INTENSITY = 20

# Emotion-based glow colors
EMOTION_COLORS = {
    'happy': '#FFD700',      # Gold/Yellow
    'sad': '#4169E1',        # Royal Blue
    'angry': '#DC143C',      # Crimson Red
    'surprise': '#FF69B4',   # Hot Pink
    'neutral': '#C0C0C0',    # Silver
    'fear': '#9370DB',       # Medium Purple
    'disgust': '#32CD32'     # Lime Green
}

# Text Display Settings
QUOTE_FONT_SIZE = 24
QUOTE_FONT_FAMILY = "Georgia"
QUOTE_COLOR = "#FFFFFF"
QUOTE_FADE_DURATION = 1.5  # seconds
QUOTE_DISPLAY_TIME = 8  # seconds to show quote

# Audio Settings
TTS_ENGINE = "pyttsx3"  # Options: "pyttsx3", "gtts"
VOICE_RATE = 120  # Speech rate (words per minute) - slower for clarity
VOICE_VOLUME = 0.8  # Volume level (0.0 to 1.0)
VOICE_ENABLED = True  # Enable/disable voice output

# Voice tone adjustments per emotion (simplified for better compatibility)
VOICE_TONES = {
    'happy': {'rate': 140},
    'sad': {'rate': 100},
    'angry': {'rate': 160},
    'surprise': {'rate': 150},
    'neutral': {'rate': 120},
    'fear': {'rate': 130},
    'disgust': {'rate': 110}
}

# System Settings
DEBOUNCE_TIME = 3  # seconds before allowing emotion change
DEBUG_MODE = True  # Set to True for debugging output
SHOW_FPS = True  # Display FPS counter
