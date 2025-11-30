# 🔧 MirrorJudge - Troubleshooting Guide

Complete guide to solving common issues with MirrorJudge.

---

## 📹 Camera Issues

### Problem: "Could not open camera" or "Camera not found"

**Causes:**
- Another application is using the webcam
- Wrong camera index
- Camera permissions denied
- Camera driver issues

**Solutions:**

1. **Close other applications using the camera:**
   - Zoom, Skype, Teams, Discord
   - Other video recording software
   - Browser tabs with camera access

2. **Try different camera index:**
   Edit `config.py`:
   ```python
   CAMERA_INDEX = 1  # Try 0, 1, 2, etc.
   ```

3. **Check camera permissions (Windows 10/11):**
   - Settings → Privacy → Camera
   - Enable "Allow apps to access your camera"
   - Enable for Python

4. **Test camera separately:**
   ```bash
   python -c "import cv2; print(cv2.VideoCapture(0).read())"
   ```

---

## 🎤 Voice/Audio Issues

### Problem: No voice output or silent

**Solutions:**

1. **Check system volume:**
   - Ensure volume is not muted
   - Check application volume mixer

2. **Test voice module:**
   ```bash
   python voice_output.py
   ```

3. **Install espeak (Linux only):**
   ```bash
   sudo apt-get install espeak
   ```

4. **Switch to gTTS (requires internet):**
   Edit `config.py`:
   ```python
   TTS_ENGINE = "gtts"
   ```
   Then install:
   ```bash
   pip install gtts pygame
   ```

5. **Reinstall pyttsx3:**
   ```bash
   pip uninstall pyttsx3
   pip install pyttsx3
   ```

### Problem: Voice is robotic or unclear

**Solutions:**

1. **Adjust voice rate:**
   Edit `config.py`:
   ```python
   VOICE_RATE = 140  # Slower (default: 150)
   ```

2. **Change voice (Windows):**
   Edit `voice_output.py` in `_configure_pyttsx3()`:
   ```python
   voices = self.engine.getProperty('voices')
   for i, voice in enumerate(voices):
       print(f"{i}: {voice.name}")
   # Choose the best one and set:
   self.engine.setProperty('voice', voices[INDEX].id)
   ```

---

## 🤖 Emotion Detection Issues

### Problem: Emotions not detected or always "neutral"

**Solutions:**

1. **Ensure good lighting:**
   - Face the light source
   - Avoid backlighting
   - Use natural or bright artificial light

2. **Position correctly:**
   - Face the camera directly
   - Distance: 50-100cm from camera
   - Ensure full face is visible

3. **Lower confidence threshold:**
   Edit `config.py`:
   ```python
   CONFIDENCE_THRESHOLD = 0.4  # Lower = more sensitive
   ```

4. **Increase smoothing:**
   Edit `config.py`:
   ```python
   EMOTION_SMOOTHING_FRAMES = 10  # More stable
   ```

5. **Enable debug mode:**
   Edit `config.py`:
   ```python
   DEBUG_MODE = True
   ```
   Check console for emotion detection values.

### Problem: Emotions change too quickly (flickering)

**Solutions:**

1. **Increase debounce time:**
   Edit `config.py`:
   ```python
   DEBOUNCE_TIME = 5  # Wait 5 seconds between reactions
   ```

2. **Increase smoothing:**
   Edit `config.py`:
   ```python
   EMOTION_SMOOTHING_FRAMES = 10
   ```

---

## 🐌 Performance Issues

### Problem: Slow, laggy, or low FPS

**Solutions:**

1. **Reduce resolution:**
   Edit `config.py`:
   ```python
   FRAME_WIDTH = 640
   FRAME_HEIGHT = 480
   ```

2. **Increase detection interval:**
   Edit `config.py`:
   ```python
   EMOTION_DETECTION_INTERVAL = 1.0  # Check every 1 second
   ```

3. **Close other applications:**
   - Close browser tabs
   - Close resource-intensive apps
   - Check Task Manager/Activity Monitor

4. **Check CPU usage:**
   - DeepFace uses CPU for emotion detection
   - Consider upgrading hardware for better performance

5. **Disable debug mode:**
   Edit `config.py`:
   ```python
   DEBUG_MODE = False
   SHOW_FPS = False
   ```

---

## 📦 Installation Issues

### Problem: "No module named 'cv2'" or similar import errors

**Solution:**
```bash
pip install opencv-python
```

### Problem: "No module named 'deepface'"

**Solution:**
```bash
pip install deepface
```

### Problem: TensorFlow installation fails

**Solutions:**

1. **Update pip:**
   ```bash
   python -m pip install --upgrade pip
   ```

2. **Install specific TensorFlow version:**
   ```bash
   pip install tensorflow==2.13.0
   ```

3. **Use CPU-only version:**
   ```bash
   pip install tensorflow-cpu
   ```

### Problem: PyQt5 installation fails

**Solutions:**

1. **Install build tools (Windows):**
   - Install Visual C++ Build Tools
   - Or install Visual Studio

2. **Use pre-built wheels:**
   ```bash
   pip install PyQt5 --prefer-binary
   ```

3. **Try PyQt6 (alternative):**
   ```bash
   pip install PyQt6
   ```
   Then modify imports in `mirror_gui.py`

---

## 🖼️ GUI Issues

### Problem: Window doesn't appear or crashes immediately

**Solutions:**

1. **Test GUI separately:**
   ```bash
   python mirror_gui.py
   ```

2. **Disable fullscreen:**
   Edit `config.py`:
   ```python
   FULLSCREEN = False
   ```

3. **Check display settings:**
   - Ensure display is connected
   - Check resolution settings
   - Try different display if using multiple monitors

### Problem: Quotes not appearing

**Solutions:**

1. **Check quote display time:**
   Edit `config.py`:
   ```python
   QUOTE_DISPLAY_TIME = 10  # Increase display time
   ```

2. **Test responses module:**
   ```bash
   python responses.py
   ```

3. **Enable debug mode:**
   Edit `config.py`:
   ```python
   DEBUG_MODE = True
   ```

---

## 🌐 DeepFace Model Download Issues

### Problem: "Cannot download model" or timeout errors

**Solutions:**

1. **Check internet connection:**
   - Ensure stable connection
   - Try different network

2. **Manual download:**
   - Models are stored in `~/.deepface/weights/`
   - Download from [DeepFace GitHub](https://github.com/serengil/deepface)
   - Place in the weights folder

3. **Use VPN:**
   - Some regions may have restricted access
   - Try using a VPN

4. **Increase timeout:**
   Edit `vision_processor.py`, add to imports:
   ```python
   import os
   os.environ['DEEPFACE_TIMEOUT'] = '300'  # 5 minutes
   ```

---

## 🔍 Debug Mode

Enable detailed logging to diagnose issues:

Edit `config.py`:
```python
DEBUG_MODE = True
SHOW_FPS = True
```

This will print:
- Module initialization status
- Camera status
- Emotion detection results
- Voice output status
- GUI events
- FPS counter

---

## 🆘 Still Having Issues?

### Collect Debug Information

1. **Enable debug mode** (see above)

2. **Run the application:**
   ```bash
   python main.py > debug.log 2>&1
   ```

3. **Check the log file** for error messages

4. **Test each module separately:**
   ```bash
   python vision_processor.py
   python voice_output.py
   python mirror_gui.py
   python responses.py
   ```

### System Information

Provide this information when seeking help:
- Operating System and version
- Python version: `python --version`
- Installed packages: `pip list`
- Error messages from console
- Debug log output

---

## 📚 Additional Resources

- **OpenCV Documentation:** https://docs.opencv.org/
- **DeepFace GitHub:** https://github.com/serengil/deepface
- **PyQt5 Documentation:** https://www.riverbankcomputing.com/static/Docs/PyQt5/
- **pyttsx3 Documentation:** https://pyttsx3.readthedocs.io/

---

## ✅ Quick Diagnostic Checklist

Run through this checklist:

- [ ] Python 3.8+ installed
- [ ] All dependencies installed (`pip install -r requirements.txt`)
- [ ] Webcam connected and working
- [ ] No other apps using webcam
- [ ] System volume not muted
- [ ] Good lighting on face
- [ ] Internet connection (for first run)
- [ ] Sufficient disk space (~500MB)
- [ ] Sufficient RAM (~2GB free)

---

*If all else fails, try reinstalling from scratch in a fresh virtual environment.*
