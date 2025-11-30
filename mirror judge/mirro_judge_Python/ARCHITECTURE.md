# 🏗️ MirrorJudge - System Architecture

Detailed technical architecture and design documentation.

---

## 📊 System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                      MirrorJudge System                      │
│                    (main.py - Controller)                    │
└─────────────────────────────────────────────────────────────┘
                              │
                              │ Orchestrates
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
        ▼                     ▼                     ▼
┌──────────────┐      ┌──────────────┐     ┌──────────────┐
│   Vision     │      │  Response    │     │    Voice     │
│  Processor   │      │  Generator   │     │   Output     │
│              │      │              │     │              │
│ - Face Det.  │      │ - Quotes DB  │     │ - TTS Engine │
│ - Emotion AI │      │ - Selection  │     │ - Modulation │
└──────────────┘      └──────────────┘     └──────────────┘
        │                     │                     │
        └─────────────────────┼─────────────────────┘
                              │
                              ▼
                      ┌──────────────┐
                      │  Mirror GUI  │
                      │              │
                      │ - Display    │
                      │ - Animation  │
                      │ - Effects    │
                      └──────────────┘
```

---

## 🔄 Data Flow

### 1. Initialization Phase

```
main.py
  │
  ├─► VisionProcessor.init()
  │     └─► Load Haar Cascade
  │     └─► Initialize DeepFace
  │
  ├─► ResponseGenerator.init()
  │     └─► Load quote database
  │
  ├─► VoiceOutput.init()
  │     └─► Initialize pyttsx3/gTTS
  │     └─► Start speech worker thread
  │
  └─► MirrorGUI.init()
        └─► Create PyQt5 window
        └─► Setup animations
```

### 2. Main Loop (30 FPS)

```
┌─────────────────────────────────────────────────┐
│ Main Update Loop (every 33ms)                   │
└─────────────────────────────────────────────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │ Capture Camera Frame  │
        └───────────────────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │  Detect Face (Fast)   │
        │   Haar Cascade        │
        └───────────────────────┘
                    │
                    ├─► No Face → Skip emotion
                    │
                    ▼ Face Found
        ┌───────────────────────┐
        │ Analyze Emotion       │
        │ (Async, every 0.5s)   │
        │   DeepFace AI         │
        └───────────────────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │ Smooth Emotion        │
        │ (5-frame buffer)      │
        └───────────────────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │ Emotion Changed?      │
        └───────────────────────┘
                    │
                    ├─► No → Continue
                    │
                    ▼ Yes
        ┌───────────────────────┐
        │ Debounce Check        │
        │ (3 seconds passed?)   │
        └───────────────────────┘
                    │
                    ├─► No → Skip
                    │
                    ▼ Yes
        ┌───────────────────────┐
        │ Get Philosophical     │
        │ Quote                 │
        └───────────────────────┘
                    │
                    ├─► GUI: Show Quote (fade in)
                    │
                    └─► Voice: Speak Quote
                            │
                            ▼
                ┌───────────────────────┐
                │ Update Frame Display  │
                └───────────────────────┘
```

---

## 🧩 Module Details

### 1. Vision Processor (`vision_processor.py`)

**Purpose:** Real-time face detection and emotion recognition

**Components:**
- **Face Detection:** OpenCV Haar Cascade (fast, ~5ms)
- **Emotion Analysis:** DeepFace (slower, ~200-500ms)
- **Smoothing Buffer:** Deque of last N emotions
- **Threading:** Async emotion analysis to avoid blocking

**Key Methods:**
```python
start_camera()              # Initialize webcam
get_frame()                 # Capture and process frame
detect_face()               # Fast face detection
analyze_emotion_async()     # Threaded emotion analysis
get_current_emotion()       # Get smoothed emotion
```

**Performance Optimizations:**
- Face detection runs every frame (fast)
- Emotion analysis runs every 0.5s (configurable)
- Async threading prevents UI blocking
- Frame smoothing reduces flickering

---

### 2. Response Generator (`responses.py`)

**Purpose:** Manage philosophical quotes database

**Components:**
- **Quote Database:** 50+ quotes across 7 emotions
- **Selection Logic:** Random with anti-repetition
- **Emotion Mapping:** Maps AI emotions to quote categories

**Key Methods:**
```python
get_intro_message()         # Opening quote
get_response(emotion)       # Get quote for emotion
get_all_emotions()          # List supported emotions
```

**Features:**
- Multiple quotes per emotion for variety
- Tracks last quote to avoid immediate repetition
- Supports custom emotion categories

---

### 3. Voice Output (`voice_output.py`)

**Purpose:** Convert text to natural speech

**Components:**
- **TTS Engine:** pyttsx3 (offline) or gTTS (online)
- **Speech Queue:** Thread-safe queue for async speech
- **Voice Modulation:** Emotion-based rate/pitch adjustment
- **Worker Thread:** Background speech processing

**Key Methods:**
```python
speak(text, emotion)        # Queue speech
is_busy()                   # Check if speaking
stop()                      # Stop current speech
wait_until_done()           # Block until finished
```

**Voice Modulation:**
```python
happy    → rate: 170, pitch: 1.2  (faster, higher)
sad      → rate: 130, pitch: 0.8  (slower, lower)
angry    → rate: 180, pitch: 1.1  (fast, sharp)
neutral  → rate: 150, pitch: 1.0  (normal)
```

---

### 4. Mirror GUI (`mirror_gui.py`)

**Purpose:** Mystical visual interface

**Components:**
- **Main Window:** PyQt5 QMainWindow (fullscreen)
- **Video Display:** QLabel with webcam feed
- **Mirror Frame:** Custom QWidget with glow effects
- **Quote Display:** Animated QLabel with fade effects
- **Animations:** QPropertyAnimation for smooth transitions

**Key Methods:**
```python
update_frame(frame)         # Display webcam frame
show_quote(text, emotion)   # Show quote with animation
hide_quote()                # Fade out quote
update_emotion(emotion)     # Change glow color
```

**Visual Effects:**
- **Vignette:** Darkened edges for mystical look
- **Glow:** Emotion-based colored glow around frame
- **Fade Animations:** Smooth quote transitions
- **Blur:** Subtle blur for magical effect

**Color Scheme:**
```python
Frame: Gold (#D4AF37)
Happy: Gold (#FFD700)
Sad: Blue (#4169E1)
Angry: Red (#DC143C)
Surprise: Pink (#FF69B4)
Neutral: Silver (#C0C0C0)
```

---

### 5. Main Controller (`main.py`)

**Purpose:** Orchestrate all modules

**Responsibilities:**
- Initialize all modules
- Manage application lifecycle
- Coordinate data flow
- Handle emotion change detection
- Implement debouncing logic
- Cleanup on exit

**Key Methods:**
```python
start()                     # Initialize and run
update()                    # Main loop (30 FPS)
process_emotion()           # Handle emotion changes
show_intro()                # Display intro message
shutdown()                  # Cleanup resources
```

**State Management:**
```python
last_emotion                # Previous emotion
last_emotion_time           # Time of last reaction
intro_shown                 # Intro displayed flag
running                     # System running flag
```

---

## 🔧 Configuration System

All settings centralized in `config.py`:

### Categories:
1. **Camera Settings** - Resolution, FPS, device index
2. **Emotion Detection** - Intervals, smoothing, thresholds
3. **GUI Settings** - Fullscreen, colors, fonts
4. **Audio Settings** - TTS engine, voice parameters
5. **System Settings** - Debug mode, debounce time

### Design Pattern:
- Single source of truth
- Easy customization
- No hardcoded values
- Import-based configuration

---

## 🧵 Threading Model

### Thread Structure:
```
Main Thread (GUI)
  │
  ├─► Vision Thread (implicit in OpenCV)
  │     └─► Camera capture
  │
  ├─► Emotion Analysis Threads (spawned as needed)
  │     └─► DeepFace processing
  │
  └─► Voice Worker Thread
        └─► TTS processing
```

### Thread Safety:
- **Vision:** Uses locks for emotion buffer
- **Voice:** Thread-safe queue for speech
- **GUI:** All updates on main thread (Qt requirement)

---

## 📦 Dependencies Graph

```
main.py
  ├─► PyQt5 (GUI framework)
  ├─► vision_processor.py
  │     ├─► opencv-python (face detection)
  │     ├─► deepface (emotion AI)
  │     └─► tensorflow (AI backend)
  │
  ├─► responses.py
  │     └─► random (quote selection)
  │
  ├─► voice_output.py
  │     ├─► pyttsx3 (offline TTS)
  │     └─► gTTS (optional online TTS)
  │
  └─► mirror_gui.py
        └─► PyQt5 (widgets, animations)
```

---

## 🎯 Design Principles

### 1. Modularity
- Each module is independent
- Clear interfaces between modules
- Easy to test individually

### 2. Separation of Concerns
- Vision: Only handles detection
- Responses: Only manages quotes
- Voice: Only handles speech
- GUI: Only handles display
- Main: Only coordinates

### 3. Configurability
- All settings in config.py
- No hardcoded values
- Easy customization

### 4. Performance
- Async emotion analysis
- Threaded speech processing
- Efficient frame processing
- Debouncing to reduce load

### 5. Extensibility
- Easy to add new emotions
- Easy to add new quotes
- Easy to swap TTS engines
- Easy to customize GUI

---

## 🔄 State Machine

```
┌─────────┐
│  INIT   │ Initialize modules
└────┬────┘
     │
     ▼
┌─────────┐
│  INTRO  │ Show welcome message
└────┬────┘
     │
     ▼
┌─────────┐
│  IDLE   │ Waiting for face
└────┬────┘
     │
     ▼
┌─────────┐
│ DETECT  │ Face found, analyzing
└────┬────┘
     │
     ▼
┌─────────┐
│ REACT   │ Emotion changed, responding
└────┬────┘
     │
     └──► Back to IDLE
```

---

## 🚀 Performance Metrics

### Target Performance:
- **GUI FPS:** 30 FPS
- **Face Detection:** 5-10ms per frame
- **Emotion Analysis:** 200-500ms (async)
- **Speech Generation:** 1-3s (async)
- **Memory Usage:** ~500MB
- **CPU Usage:** 20-40% (single core)

### Bottlenecks:
1. **DeepFace Emotion Analysis** (slowest)
   - Solution: Async processing, reduced frequency
2. **TTS Generation** (moderate)
   - Solution: Threaded queue
3. **GUI Rendering** (fast)
   - Solution: Hardware acceleration via Qt

---

## 🔐 Error Handling

### Strategy:
- **Graceful Degradation:** Continue with reduced functionality
- **Fallbacks:** Text output if voice fails
- **Logging:** Debug mode for troubleshooting
- **User Feedback:** Clear error messages

### Error Recovery:
```python
Camera Fail → Retry with different index
TTS Fail → Print text to console
Emotion Fail → Default to neutral
GUI Fail → Exit gracefully
```

---

## 📈 Future Architecture Improvements

### Potential Enhancements:
1. **GPU Acceleration** - Use TensorFlow GPU for faster emotion detection
2. **Model Caching** - Pre-load DeepFace models
3. **Multi-face Support** - Detect multiple people
4. **Cloud Integration** - Online voice synthesis
5. **Database Backend** - Store interaction history
6. **Plugin System** - Extensible response modules
7. **REST API** - Remote control interface

---

*This architecture is designed for maintainability, performance, and extensibility.*
