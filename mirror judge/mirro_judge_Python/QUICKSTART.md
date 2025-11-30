# 🚀 MirrorJudge - Quick Start Guide

Get up and running with MirrorJudge in 5 minutes!

---

## ⚡ Installation (3 Steps)

### 1️⃣ Install Python Dependencies

Open terminal/command prompt in the project folder and run:

```bash
pip install -r requirements.txt
```

**⏱️ This will take 2-5 minutes** (downloads ~200MB of packages)

---

### 2️⃣ First Run - Model Download

The first time you run MirrorJudge, DeepFace will download AI models:

```bash
python main.py
```

**⏱️ First run takes 3-5 minutes** (downloads ~100MB of AI models)

The models are cached, so subsequent runs will be instant!

---

### 3️⃣ You're Done! 🎉

The mirror will:
1. Open in fullscreen
2. Show your webcam feed
3. Detect your face
4. Analyze your emotion
5. Speak philosophical wisdom

---

## 🎮 Controls

| Key | Action |
|-----|--------|
| `ESC` or `Q` | Exit application |
| `F11` | Toggle fullscreen |

---

## 🔧 Common Issues

### ❌ "Camera not found"
**Solution:** Another app is using your webcam. Close Zoom, Skype, etc.

### ❌ "No module named 'cv2'"
**Solution:** Run `pip install opencv-python`

### ❌ Voice not working
**Solution:** Check system volume. On Linux, install espeak: `sudo apt-get install espeak`

### ❌ Slow performance
**Solution:** Edit `config.py`:
```python
FRAME_WIDTH = 640
FRAME_HEIGHT = 480
EMOTION_DETECTION_INTERVAL = 1.0
```

---

## 🎨 Quick Customization

### Change Quote Display Time
Edit `config.py`:
```python
QUOTE_DISPLAY_TIME = 10  # Show quotes for 10 seconds
```

### Disable Fullscreen
Edit `config.py`:
```python
FULLSCREEN = False
```

### Change Voice Speed
Edit `config.py`:
```python
VOICE_RATE = 120  # Slower (default: 150)
VOICE_RATE = 180  # Faster
```

---

## 🧪 Test Individual Components

Test each module separately to verify everything works:

```bash
# Test emotion detection
python vision_processor.py

# Test voice output
python voice_output.py

# Test GUI
python mirror_gui.py

# Test responses
python responses.py
```

---

## 📖 Need More Help?

Read the full **README.md** for:
- Detailed configuration options
- Troubleshooting guide
- Advanced customization
- Architecture explanation

---

## 🌟 Enjoy Your Mystical Mirror!

*"The mirror is honest, but it only lies about what we refuse to admit."*
