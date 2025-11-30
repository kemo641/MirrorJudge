# MirrorJudge – Technical Overview

This document provides a complete technical overview of the MirrorJudge project: architecture, algorithms, data pipeline, training/testing, model persistence, runtime configuration, dependencies, usage, and troubleshooting.


## 1) System Architecture
- **Vision**: Webcam capture, face detection (OpenCV Haar), emotion analysis (DeepFace + optional custom Keras model), temporal smoothing.
- **Hybrid Fusion**: Combines DeepFace probabilities with a compact MobileNetV2 classifier via three fusion modes.
- **Dialogue**: Emotion-to-quote mapping with variation and repetition avoidance.
- **Voice**: Text-to-speech (pyttsx3 offline; optional gTTS online).
- **GUI**: PyQt5 real-time mirror UI, glow and vignette effects, animated quotes.
- **Config**: All runtime knobs in `config.py`.

High-level flow:
1. Capture frame from camera.
2. Detect face via Haar classifier, compute ROI.
3. DeepFace emotion analysis (ROI-first with `detector_backend='skip'`, then fallbacks: retinaface/mtcnn/opencv).
4. Optional custom Keras model predicts probabilities on preprocessed ROI.
5. Fuse probabilities (weighted/agreement/dynamic) → final label + confidence.
6. Smooth over time and debounce changes.
7. Update GUI and speak a response.

Relevant files:
- `vision_processor_clean.py` (used by `main.py`) and `vision_processor.py` (enhanced variant).
- `hybrid_emotion.py` (fusion logic and custom model loading).
- `fer_data.py` (training data pipeline).
- `train_fer_custom.py` (train and export compact model).
- `responses.py`, `voice_output.py`, `mirror_gui.py`, `config.py`.


## 2) Algorithms and Models
- **Face Detection**: OpenCV Haar cascade (`haarcascade_frontalface_default.xml`). ROI selection uses the largest detected face.
- **Emotion Recognition (DeepFace)**: Runs `DeepFace.analyze(..., actions=['emotion'])` on ROI (preferred) or full frame. Backends attempted in order: `skip(ROI)`, then `retinaface`, `mtcnn`, `opencv`.
- **Neutral Bias Mitigation**: If DeepFace’s dominant is `neutral`, logic may switch to the next-most probable non-neutral class under thresholds.
- **Temporal Smoothing**: Deques buffer recent predictions and combine with confidence weighting (recency bias in `vision_processor.py`, simple average in `vision_processor_clean.py`).
- **Hybrid Fusion (DeepFace + Custom Keras)** in `hybrid_emotion.py`:
  - Classes: `['angry','disgust','fear','happy','sad','surprise','neutral']`.
  - Pretrained → vector from DeepFace probabilities; Custom → softmax from MobileNetV2.
  - Modes:
    - `weighted`: `fused = w * pre + (1 - w) * custom`.
    - `agreement`: Use the model with higher max-prob unless both agree.
    - `dynamic`: If DeepFace max-prob < threshold → use custom; otherwise fall back to `weighted`.
  - Tunables in `config.py`: `HYBRID_ENABLED`, `HYBRID_FUSION_MODE`, `HYBRID_WEIGHT_PRETRAINED`, `HYBRID_CONF_THRESHOLD`.
- **Custom Classifier**: Compact MobileNetV2 backbone (ImageNet weights) + GAP + Dropout + Dense(softmax). Name: `fer_mobilenetv2_compact` (<5M params). Input 224×224 RGB in [-1, 1].


## 3) Training Pipeline
- Entrypoint: `python train_fer_custom.py --csv path/to/fer2013.csv [options]`.
- Data source: Kaggle FER-2013 CSV with columns `emotion,pixels,Usage`.
- Parsing (`fer_data.py`):
  - Convert `pixels` string → 48×48 grayscale → stack to 3 channels → resize to `image_size` (default 224) → scale to [-1, 1].
  - `tf.data` pipeline builds `train_ds` and `val_ds`. Augmentation: horizontal flip for train only.
  - Validation uses `PublicTest` by default; `PrivateTest` ignored for simplicity.
- Model (`train_fer_custom.py`):
  - Build MobileNetV2(base frozen, width `alpha=0.5` default), Dropout, Dense NUM_CLASSES.
  - Optimizer: Adam (`--lr`, default 3e-4). Loss: sparse categorical cross-entropy. Metric: accuracy.
  - Callbacks: `ModelCheckpoint(save_best_only=True, monitor='val_accuracy')`, `EarlyStopping`, `ReduceLROnPlateau`.
  - Evaluation prints JSON `{val_loss, val_accuracy}`.
  - Final `model.save()` to `config.CUSTOM_MODEL_PATH` (default: `models/fer_mobilenetv2_compact.h5`).
- Optional GPU acceleration: Attempts memory growth, mixed precision, XLA JIT, TF32 where supported.

Key CLI args:
- `--csv`: Path to FER-2013 CSV. Required.
- `--batch`: Default 64.
- `--image_size`: Default 224.
- `--epochs`: Default 20.
- `--alpha`: MobileNetV2 width multiplier (default 0.5).
- `--dropout`: Default 0.2.
- `--unfreeze_last`: Unfreeze last N base layers for fine-tuning (default 0).
- `--lr`: Default 3e-4.
- `--model_out`: Output path (default `config.CUSTOM_MODEL_PATH`).


## 4) Testing and Evaluation
- Model-level: `model.evaluate(val_ds)` during training prints validation metrics.
- App-level: Multiple GUI and response tests (`test_*.py`) validate rendering, layout, and quote logic.
- Real-time validation: Run the app and observe smoothed emotions and confidence.


## 5) Database and State Handling
- No external database is used.
- “Database” of quotes is an in-memory Python dict in `responses.py`.
- No user data is persisted; frames and emotions are processed in-memory. gTTS, if enabled, sends text to Google TTS.

If you plan to add a DB (e.g., for logs/analytics), recommended options:
- Lightweight: SQLite (local), or TinyDB.
- Full-fledged: PostgreSQL/MySQL via SQLAlchemy.
- Log only anonymized stats; never store raw frames without consent.


## 6) Model Saving and Loading
- Default model path in `config.py`: `CUSTOM_MODEL_PATH = "models/fer_mobilenetv2_compact.h5"`.
- Format: Keras HDF5 (`.h5`) saved with `model.save()`.
- Loading (in-app): `hybrid_emotion._ensure_model_loaded()` lazily imports TensorFlow and loads the model when first needed.
- Preprocessing for the custom model (`hybrid_emotion._preprocess_bgr_image`):
  - Convert BGR→RGB, resize to 224×224, convert to float32, scale to [-1, 1], add batch dim.


## 7) Using the Saved Model
- In-app usage (recommended):
  - Set `HYBRID_ENABLED = True` in `config.py`.
  - Place your trained model at `config.CUSTOM_MODEL_PATH`.
  - The runtime automatically fuses DeepFace and the custom model via the selected fusion mode.
- Programmatic usage (from Python code):
  - Use `hybrid_emotion.hybrid_predict(image_bgr)` to get a label.
  - Use `hybrid_emotion.hybrid_predict_proba(image_bgr)` to get `(label, confidence, probability_vector)`.
  - Input must be an OpenCV BGR image (e.g., from `cv2.VideoCapture`).


## 8) Configuration Reference (`config.py`)
- Camera: `CAMERA_INDEX`, `FRAME_WIDTH`, `FRAME_HEIGHT`, `FPS`.
- Emotion: `EMOTION_DETECTION_INTERVAL`, `EMOTION_SMOOTHING_FRAMES`, `CONFIDENCE_THRESHOLD`.
- Hybrid: `HYBRID_ENABLED`, `HYBRID_FUSION_MODE`, `HYBRID_WEIGHT_PRETRAINED`, `HYBRID_CONF_THRESHOLD`, `CUSTOM_MODEL_PATH`.
- GUI: `WINDOW_TITLE`, `FULLSCREEN`, color map `EMOTION_COLORS`, glow `MIRROR_GLOW_INTENSITY`.
- Text: `QUOTE_FONT_*`, `QUOTE_FADE_DURATION`, `QUOTE_DISPLAY_TIME`.
- Audio: `TTS_ENGINE`, `VOICE_RATE`, `VOICE_VOLUME`, `VOICE_ENABLED`, `VOICE_TONES`.
- System: `DEBOUNCE_TIME`, `DEBUG_MODE`, `SHOW_FPS`.


## 9) Dependencies and Environment
- Python 3.9–3.10 recommended.
- Key packages (see `requirements.txt`):
  - OpenCV `opencv-python==4.7.0.72`
  - DeepFace `>=0.0.79`
  - TensorFlow CPU `==2.10.1` (GPU optional if you install a compatible build; code attempts GPU features when available)
  - PyQt5 (GUI)
  - Numpy `==1.23.5`, Pillow
  - TTS: `pyttsx3`, optional `gTTS`, `pygame`
- OS: Windows (project includes `.bat` helpers). Linux/macOS also possible with compatible drivers.
- Hardware: Any webcam; GPU accelerates training/inference for the custom model (DeepFace has its own backends).


## 10) Running the Application
- Fast start (Windows): double-click `run.bat` or run `python main.py`.
- Alternate UIs: `simple_main.py`, `magic_main.py` with corresponding `*_gui.py`.
- Quit: Press `Esc` or `Q`.


## 11) Development Notes
- Real-time stability: Smoothing buffer and debounce prevent frequent emotion flips.
- Performance tips:
  - Increase `EMOTION_DETECTION_INTERVAL` (e.g., 0.3→0.5s) to reduce CPU.
  - Use ROI-first path (`skip` backend) by ensuring face detection runs reliably.
  - Reduce `FRAME_WIDTH`/`FRAME_HEIGHT` if needed.
  - Set `HYBRID_FUSION_MODE='dynamic'` for robust behavior.
- Training tips:
  - Start with frozen base, then set `--unfreeze_last` for light fine-tuning.
  - Ensure FER-2013 CSV integrity; malformed rows are handled defensively.
  - Track `val_accuracy` and adjust `alpha`, `dropout`, and `image_size` as needed.


## 12) Privacy and Security
- Frames are processed locally and are not saved by default.
- If `TTS_ENGINE='gtts'` is used, spoken text is sent to Google’s TTS service.
- Do not log raw frames or personally identifying data without consent.


## 13) FAQ
- "Where is the model saved?" → `models/fer_mobilenetv2_compact.h5` (configurable).
- "Do we use a database?" → No. Quotes are in-memory in `responses.py`.
- "How to switch off hybrid?" → Set `HYBRID_ENABLED=False` in `config.py`.
- "How to use the model programmatically?" → Call `hybrid_emotion.hybrid_predict(_proba)` with BGR images.
- "Why DeepFace returns neutral often?" → Neutral-bias mitigation logic and hybrid fusion help; adjust thresholds.


## 14) File Map (Key)
- `main.py` – App entry; wires modules; GUI loop.
- `vision_processor_clean.py` – Real-time vision + DeepFace + hybrid fusion + smoothing.
- `hybrid_emotion.py` – Fusion algorithms and Keras model loader/preprocess.
- `fer_data.py` – CSV parsing and `tf.data` dataset builder.
- `train_fer_custom.py` – Training script and model export.
- `mirror_gui.py` – PyQt5 UI, frame rendering, glow & quotes.
- `responses.py` – Emotion → text mapping with variation.
- `voice_output.py` – TTS engines and emotion-based rate changes.
- `config.py` – All parameters and paths.


---
If you need this merged into `README.md` or localized to Arabic, let us know which sections to include and preferred tone (end-user vs. developer).
