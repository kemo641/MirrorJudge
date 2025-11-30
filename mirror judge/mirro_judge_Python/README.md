# 🪞 MirrorJudge - The Mystical Smart Mirror

A Python-based virtual smart mirror that uses AI to detect your emotions and responds with philosophical wisdom through a mystical interface.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![OpenCV](https://img.shields.io/badge/OpenCV-4.8+-green.svg)
![PyQt5](https://img.shields.io/badge/PyQt5-5.15+-orange.svg)

---

## ✨ Features

- 🎭 **Real-time Emotion Detection** - Uses DeepFace AI to analyze facial emotions
- 🗣️ **Voice Responses** - Speaks philosophical quotes with emotion-based voice modulation
- 🎨 **Mystical Interface** - Beautiful mirror frame with emotion-based glow effects
- 📜 **Philosophical Wisdom** - Multiple responses for each emotion (happy, sad, angry, surprised, neutral, fear, disgust)
- 🎬 **Smooth Animations** - Fade effects and transitions for an aesthetic experience
- 🔊 **Text-to-Speech** - Natural voice output using pyttsx3 (offline) or gTTS (online)

---

## 🏗️ System Architecture

The project is organized into modular components:

```
mirror_judge2/
├── magic_main.py          # Magic Mirror / "Mirror Judge" (Tkinter) main entry point
├── magic_mirror_gui.py    # Mirror Judge wooden portrait GUI (Tkinter)
├── main.py                # Original MirrorJudge controller (PyQt5)
├── mirror_gui.py          # Original mystical mirror GUI (PyQt5)
├── simple_main.py         # Simple mirror controller (debug / low-spec)
├── simple_mirror_gui.py   # Simple Tkinter mirror GUI
├── vision_processor.py    # Face detection & emotion recognition (DeepFace + OpenCV)
├── responses.py           # Philosophical quote database
├── voice_output.py        # Text-to-speech engine
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
└── README.md              # This file
```

### Module Breakdown

1. **Core System (`main.py`)**
   - Orchestrates all modules
   - Manages application lifecycle
   - Handles emotion change detection with debouncing

2. **Vision Module (`vision_processor.py`)**
   - OpenCV for face detection (Haar Cascade)
   - DeepFace for emotion classification
   - Frame smoothing to avoid flickering
   - Async emotion analysis for performance

3. **Audio Module (`voice_output.py`)**
   - pyttsx3 for offline TTS
   - gTTS support for online TTS
   - Emotion-based voice modulation (rate, pitch)
   - Threaded speech queue

4. **Dialogue Module (`responses.py`)**
   - 50+ philosophical quotes
   - Emotion-to-text mapping
   - Anti-repetition logic
   - Support for 7 emotions + intro messages

5. **GUI Module (`mirror_gui.py`)**
   - PyQt5-based interface
   - Mystical mirror frame with glow effects
   - Vignette and blur effects
   - Smooth quote animations
   - Emotion-based color themes

---

## 🚀 Installation

### Prerequisites

- Python 3.8 or higher
- Webcam
- Windows/Linux/macOS

### Step 1: Clone or Download

```bash
cd mirror_judge2
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

**Note:** The first time you run the application, DeepFace will automatically download the required AI models (~100MB). This may take a few minutes.

### Step 3: Run the Application (Mirror Judge UI)

Recommended entry point (wooden portrait mirror, Tkinter):

```bash
python magic_main.py
```

Alternative modes:

- Original PyQt5 mystical mirror:

  ```bash
  python main.py
  ```

- Simple/debug mirror UI:

  ```bash
  python simple_main.py
  ```

---

## 🎮 Usage

1. **Launch the application (Mirror Judge / Magic Mirror):**
   ```bash
   python magic_main.py
   ```

2. **Position yourself in front of the webcam**
   - The mirror will detect your face automatically
   - Your emotion will be analyzed in real-time

3. **Listen to the wisdom**
   - When your emotion changes, the mirror will speak a philosophical quote
   - The frame glow color changes based on your emotion
   - Quotes fade in and out smoothly

4. **Controls:**
   - `ESC` or `Q` - Exit the application
   - `F11` - Toggle fullscreen mode

---

## ⚙️ Configuration

Edit `config.py` to customize the behavior:

### Camera Settings
```python
CAMERA_INDEX = 0              # Webcam index
FRAME_WIDTH = 1280            # Resolution width
FRAME_HEIGHT = 720            # Resolution height
```

### Emotion Detection
```python
EMOTION_DETECTION_INTERVAL = 0.5    # Seconds between checks
EMOTION_SMOOTHING_FRAMES = 5        # Frames to average
CONFIDENCE_THRESHOLD = 0.6          # Minimum confidence
```

### GUI Settings
```python
FULLSCREEN = True                   # Start in fullscreen
QUOTE_DISPLAY_TIME = 8              # Seconds to show quote
QUOTE_FONT_SIZE = 24                # Font size
```

### Audio Settings
```python
TTS_ENGINE = "pyttsx3"              # "pyttsx3" or "gtts"
VOICE_RATE = 150                    # Speech rate (WPM)
VOICE_VOLUME = 0.9                  # Volume (0.0 to 1.0)
```

### Emotion Colors
```python
EMOTION_COLORS = {
    'happy': '#FFD700',      # Gold
    'sad': '#4169E1',        # Blue
    'angry': '#DC143C',      # Red
    'surprise': '#FF69B4',   # Pink
    'neutral': '#C0C0C0',    # Silver
}
```

---

## 🧪 Testing Individual Modules

Each module can be tested independently:

### Test Vision Processor
```bash
python vision_processor.py
```
Shows webcam feed with emotion detection overlay.

### Test Voice Output
```bash
python voice_output.py
```
Speaks test phrases with different emotions.

### Test GUI

```bash
python mirror_gui.py          # Original PyQt5 GUI
python magic_mirror_gui.py    # Mirror Judge Tkinter GUI
```
Displays the mirror interfaces with sample quotes.

### Test Responses
```bash
python responses.py
```
Prints all available philosophical quotes.

---

## 🎨 Emotion-Response Mapping

| Emotion | Glow Color | Example Quote |
|---------|-----------|---------------|
| **Happy** | Gold | "Your smile today tells tomorrow that the world is still beautiful." |
| **Sad** | Blue | "Tears often write what words cannot express." |
| **Angry** | Red | "Silence is sometimes stronger than a shout of rage." |
| **Surprise** | Pink | "The universe is full of secrets, and every wonder is an invitation to explore." |
| **Neutral** | Silver | "Sometimes, being still is the clearest form of thought." |
| **Fear** | Purple | "Courage is not the absence of fear, but action despite it." |
| **Disgust** | Green | "Your rejection of the unacceptable defines your character." |

---

## 🔧 Troubleshooting

### Camera Not Working
- Check if another application is using the webcam
- Try changing `CAMERA_INDEX` in `config.py` (0, 1, 2, etc.)
- Verify webcam permissions

### No Voice Output
- Check system volume
- For pyttsx3 issues on Linux: `sudo apt-get install espeak`
- Try switching to gTTS: set `TTS_ENGINE = "gtts"` in `config.py`

### Slow Performance
- Reduce `FRAME_WIDTH` and `FRAME_HEIGHT` in `config.py`
- Increase `EMOTION_DETECTION_INTERVAL` to 1.0 or higher
- Close other resource-intensive applications

### Emotion Detection Not Accurate
- Ensure good lighting
- Face the camera directly
- Increase `EMOTION_SMOOTHING_FRAMES` for more stable detection
- Adjust `CONFIDENCE_THRESHOLD` (lower = more sensitive)

### DeepFace Model Download Issues
- Ensure stable internet connection on first run
- Models are cached in `~/.deepface/weights/`
- Manually download from [DeepFace GitHub](https://github.com/serengil/deepface) if needed

---

## 🛠️ Advanced Customization

### Adding New Emotions
1. Edit `responses.py` - add quotes to the `responses` dictionary
2. Edit `config.py` - add color to `EMOTION_COLORS`
3. Edit `config.py` - add voice tone to `VOICE_TONES`

### Changing Voice
For pyttsx3, edit `voice_output.py`:
```python
voices = self.engine.getProperty('voices')
self.engine.setProperty('voice', voices[INDEX].id)  # Change INDEX
```

### Custom Mirror Frame
Edit `mirror_gui.py` - modify the `MirrorFrame.paintEvent()` method to change frame appearance.

### Adding Background Music
Add ambient sound in `main.py` using pygame:
```python
import pygame
pygame.mixer.init()
pygame.mixer.music.load('ambient.mp3')
pygame.mixer.music.play(-1)  # Loop forever
```

---

## 📚 Dependencies

- **opencv-python** - Computer vision and face detection
- **deepface** - AI-powered emotion recognition
- **tensorflow** - Deep learning backend for DeepFace
- **mediapipe** - Face landmark detection (optional)
- **PyQt5** - GUI framework
- **pyttsx3** - Offline text-to-speech
- **gTTS** - Online text-to-speech (optional)
- **numpy** - Numerical operations
- **Pillow** - Image processing

---

## 🎯 Future Enhancements

- [ ] Add gesture recognition
- [ ] Multi-language support
- [ ] Custom voice recordings
- [ ] Emotion history tracking
- [ ] Daily mood reports
- [ ] Integration with smart home devices
- [ ] Face recognition for personalized responses
- [ ] Background music that changes with emotion

---

## 📝 License

This project is open source and available for educational purposes.

---

## 🙏 Acknowledgments

- **DeepFace** - For emotion recognition AI
- **OpenCV** - For computer vision capabilities
- **PyQt5** - For the beautiful GUI framework
- **pyttsx3** - For offline text-to-speech

---

## 📧 Support

For issues, questions, or suggestions, please check the troubleshooting section above or review the code comments for detailed explanations.

---

## 🌟 Enjoy Your Mystical Mirror!

*"In every reflection, there is a part of you you have yet to face…"*

---

**Made with ❤️ and Python**
