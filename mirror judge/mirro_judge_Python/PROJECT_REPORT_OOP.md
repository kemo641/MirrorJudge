# MirrorJudge – تقرير تقني شامل (OOP)

## بيانات المقرر
- المقرر: البرمجة كائنية التوجه (OOP)
- الطلاب:
  - ١.عبدالكريم خالد الميثالي
  - ٢.نصرالدين المغدي
  - ٣.عبدالرحمن شرهان
- التاريخ: [أدخل التاريخ]

## ملخص تنفيذي
MirrorJudge هو تطبيق مرآة ذكية للتعرّف على الانفعالات الوجهية في الزمن الحقيقي. يعتمد على نموذجين:
- نموذج جاهز عبر DeepFace لاستخراج احتمالات المشاعر مباشرة.
- نموذج مخصص صغير مبني على MobileNetV2 ومدرّب على FER-2013.

تقوم وحدة «الدمج الهجين» بدمج مخرجات النموذجين لرفع الاستقرار والدقة. هذا التقرير يشرح الخوارزميات، بيانات التدريب، خطوات التدريب، التقييم والاختبار، آلية حفظ/تحميل النموذج، وكيفية استخدامه بعد الحفظ. كما يوضح وضع قواعد البيانات حاليًا وتصميمًا مقترحًا للتخزين عند الحاجة.


## Executive Summary
MirrorJudge is a smart-mirror application that analyzes facial emotions in real time and responds with contextual philosophical quotes and voice output. The system integrates computer vision, deep learning, classical ML baselines (design section), and GUI to provide an interactive user experience. Core emotion recognition is powered by DeepFace with an optional custom MobileNetV2 classifier trained on the FER-2013 dataset. A hybrid fusion module combines both for robustness. This report documents architecture, algorithms, training/testing flows, dataset reference, model persistence, runtime usage, challenges encountered, and proposed improvements. Placeholders are provided to add project figures.

[Figure 1: System overview diagram – Add image here]


## 1. System Overview and Data Flow
- Capture frames from webcam.
- Face detection using OpenCV Haar cascade; ROI extraction for precision.
- Emotion analysis via DeepFace on ROI (preferred) with backends fallback. Optionally, custom Keras model predicts probabilities.
- Hybrid fusion merges DeepFace and custom model outputs into a final label and confidence.
- Temporal smoothing and debounce reduce jitter.
- GUI displays video, glow effects, and quotes; TTS speaks responses.

[Figure 2: Data flow – camera → detection → analysis → fusion → smoothing → GUI/TTS – Add image here]


## 2. Libraries and Tools
- Python 3.9–3.10
- Computer Vision & AI
  - OpenCV (opencv-python==4.7.0.72)
  - DeepFace (>=0.0.79)
  - TensorFlow CPU (==2.10.1) for custom Keras model
  - NumPy (==1.23.5), Pillow
- GUI: PyQt5
- Audio/TTS: pyttsx3 (offline), optional gTTS + pygame
- Utilities: python-dotenv, protobuf
- OS: Windows target; works on Linux/macOS with compatible drivers

Source: requirements.txt

```text
opencv-python==4.7.0.72
deepface>=0.0.79
tensorflow-cpu==2.10.1
PyQt5>=5.15.9
numpy==1.23.5
Pillow>=10.0.0
pyttsx3>=2.90
gTTS>=2.3.2
pygame>=2.5.0
python-dotenv>=1.0.0
protobuf==3.19.6
```


## 3. Dataset (Kaggle)
- Dataset: FER-2013 (facial expression recognition), CSV with columns: `emotion`, `pixels`, `Usage`.
- Emotion classes: angry, disgust, fear, happy, sad, surprise, neutral.
- Link (to be provided): [Add Kaggle FER-2013 link here]
- Note: In code, `PublicTest` is used for validation and `Training` for training. `PrivateTest` can be held out for final testing.

[Figure 3: Sample images/labels – Add image here]

Key loader (from `fer_data.py`):

```python
# Converts pixels to 48x48 gray → 3-channel → resize → scale to [-1,1]
img = arr.reshape(48, 48)
img = np.stack([img, img, img], axis=-1)
img = tf.image.resize(img, (image_size, image_size), method='bilinear').numpy()
img = (img / 127.5) - 1.0
```


## 4. Algorithms
### 4.1 Face Detection
- OpenCV Haar cascade (`haarcascade_frontalface_default.xml`).
- Largest face is used as the ROI. The ROI-first path enables DeepFace `detector_backend='skip'` for speed/precision.

```python
faces = self.face_cascade.detectMultiScale(
    gray, scaleFactor=1.05, minNeighbors=3, minSize=(60, 60)
)
if len(faces) > 0:
    largest_face = max(faces, key=lambda r: r[2] * r[3])
    return True, largest_face
```

### 4.2 Emotion Recognition (DeepFace)
- Primary analysis via `DeepFace.analyze(..., actions=['emotion'])`.
- Backend strategy: ROI with `skip` first; fallbacks to `retinaface`, `mtcnn`, `opencv`.

```python
result = DeepFace.analyze(
    face_roi_norm,
    actions=['emotion'],
    detector_backend='skip',
    enforce_detection=False,
    silent=True
)
```

- Neutral-bias mitigation: logic to consider the second-highest non-neutral probability.

### 4.3 Custom Compact Classifier (Keras MobileNetV2)
- Base: MobileNetV2 (ImageNet weights), frozen by default; width multiplier `alpha`.
- Head: GAP → Dropout → Dense(NUM_CLASSES, softmax). Input 224×224, scaled to [-1,1].

```python
base = tf.keras.applications.MobileNetV2(
    input_shape=(image_size, image_size, 3),
    include_top=False,
    weights='imagenet',
    alpha=alpha
)
...
outputs = tf.keras.layers.Dense(num_classes, activation='softmax', dtype='float32')(x)
```

### 4.4 Hybrid Fusion (DeepFace + Keras)
- Classes: `['angry','disgust','fear','happy','sad','surprise','neutral']`.
- Modes:
  - Weighted: `fused = w * pre + (1 - w) * custom`
  - Agreement: choose distribution with higher top-prob unless both agree
  - Dynamic: if DeepFace max-prob < threshold → use custom; else weighted

```python
if m == 'weighted':
    fused = _fuse_weighted(pre_vec, cust_vec, w)
elif m == 'agreement':
    fused = _fuse_agreement(pre_vec, cust_vec)
else:
    fused = _fuse_dynamic(pre_vec, cust_vec, w, th)
```

### 4.5 Classical ML Baselines (Design/Add-on)
To broaden methodology and for reporting, we include standard baselines as design options (not implemented in current repo). Two common feature sources:
- Raw FER-2013 pixels (48×48) → flatten/normalize.
- DeepFace embeddings (face descriptor) → compact features for scikit-learn.

Baselines to consider (train on train split; evaluate on `PublicTest`):
- Regression (Logistic Regression)
  - Multinomial softmax over classes.
  - Regularization: L2 with `C` tuning.
- Support Vector Machines (SVM)
  - Linear or RBF kernel; scale features; tune `C`, `gamma`.
- k-Nearest Neighbors (k-NN)
  - Tune `k` and distance metric; may be slower but simple baseline.
- Decision Tree
  - Tune depth/impurity; interpretable tree.
- Random Forest
  - Ensemble of trees; tune number of estimators and depth.

Implementation sketch (example with DeepFace embeddings):

```python
# Pseudocode (scikit-learn)
X_train, y_train = embeddings_train, labels_train
X_val, y_val = embeddings_val, labels_val

from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression

clf = make_pipeline(StandardScaler(),
                    LogisticRegression(max_iter=200, multi_class='multinomial'))
clf.fit(X_train, y_train)
acc = clf.score(X_val, y_val)
print({'val_accuracy': acc})
```

Status: Baselines proposed for the report; not part of the shipped runtime. They can be added in a separate `baselines/` module if desired.


## 5. Training Procedure and Stages
- Data: `Training` used for training; `PublicTest` for validation.
- Preprocessing: grayscale → 3ch → resize to 224×224 → scale [-1,1]. Augmentation: random horizontal flip (train only).
- Optimization: Adam (`--lr` default 3e-4), loss: sparse categorical cross-entropy, metric: accuracy.
- Callbacks: ModelCheckpoint (monitor `val_accuracy`, save_best_only), EarlyStopping, ReduceLROnPlateau.
- Fine-tuning: Optional unfreeze of last N base layers via `--unfreeze_last`.

Compile and train (from `train_fer_custom.py`):

```python
opt = tf.keras.optimizers.Adam(learning_rate=args.lr)
model.compile(optimizer=opt, loss='sparse_categorical_crossentropy', metrics=['accuracy'], steps_per_execution=50)
...
history = model.fit(train_ds, validation_data=val_ds, epochs=args.epochs, callbacks=[ckpt, early, reduce])
```

Evaluation summary:

```python
eval_res = model.evaluate(val_ds, verbose=0)
print(json.dumps({'val_loss': float(eval_res[0]), 'val_accuracy': float(eval_res[1])}, indent=2))
```

Model artifact: `models/fer_mobilenetv2_compact.h5` (configurable).


## 6. Testing and Evaluation
- Validation metrics are printed at train end.
- App tests: `test_*.py` files cover GUI rendering, responses, and layouts.
- Real-time manual test: run app, monitor smoothed emotion and confidence logging (debug mode).
- Recommended metrics extensions: confusion matrix, class-wise F1.

[Figure 4: Confusion matrix – Add image here]


## 7. Model Persistence and Runtime Loading
- Saved as Keras `.h5` file: `config.CUSTOM_MODEL_PATH = "models/fer_mobilenetv2_compact.h5"`.
- Lazy load at runtime only if file exists; avoids TF import unless needed.

```python
from tensorflow.keras.models import load_model
_CUSTOM_MODEL = load_model(config.CUSTOM_MODEL_PATH, compile=False)
```

Preprocessing for inference (from `hybrid_emotion.py`):

```python
img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
img_resized = cv2.resize(img_rgb, target_size, interpolation=cv2.INTER_LINEAR)
img_resized = (img_resized / 127.5) - 1.0
img_resized = np.expand_dims(img_resized, axis=0)
```


## 8. Usage Guide
- Training (Keras model):
  - `python train_fer_custom.py --csv path/to/fer2013.csv --epochs 20 --batch 64 --image_size 224 --alpha 0.5 --dropout 0.2 --unfreeze_last 0`
- Running the app:
  - Windows: `run.bat` or `python main.py`
  - Quit: press `Esc` or `Q`.
- Programmatic API:
  - `hybrid_emotion.hybrid_predict(image_bgr)` → label
  - `hybrid_emotion.hybrid_predict_proba(image_bgr)` → `(label, confidence, vector)`


## 9. Challenges Encountered (Issues)
- UI Issues
  - Overlay ordering and resizing edge cases.
  - Fixes: consistent `raise_()` for overlays, `resizeEvent` adjustments.
- Analysis Delay
  - Emotion analysis can be slow depending on backend and hardware.
  - Mitigations: ROI-first with `skip`, detection interval throttling, smaller frame sizes.
- Audio Issues
  - pyttsx3 voice selection and rate inconsistencies across OS.
  - Mitigations: safer defaults, error handling, optional gTTS fallback.
- Library Compatibility
  - TensorFlow/DeepFace/OpenCV version constraints; protobuf pinning required.
  - Mitigations: pinned versions in `requirements.txt`.
- Display Problems
  - Frame scaling/aspect ratio and performance.
  - Mitigations: use `Qt.SmoothTransformation`, GPU-friendly effects, reduced resolution.

[Figure 5: Example UI glitch & fix – Add image here]


## 10. Proposed Improvements
- Add a dedicated baseline module (Regression, SVM, k-NN, DT, RF) using DeepFace embeddings.
- Export metrics dashboard: confusion matrices, PR curves, per-class F1.
- On-device optimization: TensorRT/ONNX, quantization, pruning.
- Backend auto-selection based on FPS target; adaptive interval.
- Expand response database; multi-language TTS and localization.
- Privacy: optional local-only TTS and opt-in telemetry.


## 11. Configuration Reference (config.py)
Key parameters:
- Camera: `CAMERA_INDEX`, `FRAME_WIDTH`, `FRAME_HEIGHT`, `FPS`
- Emotion: `EMOTION_DETECTION_INTERVAL`, `EMOTION_SMOOTHING_FRAMES`, `CONFIDENCE_THRESHOLD`
- Hybrid: `HYBRID_ENABLED`, `HYBRID_FUSION_MODE`, `HYBRID_WEIGHT_PRETRAINED`, `HYBRID_CONF_THRESHOLD`, `CUSTOM_MODEL_PATH`
- GUI: `WINDOW_TITLE`, `FULLSCREEN`, `EMOTION_COLORS`
- Text: `QUOTE_FONT_*`, `QUOTE_FADE_DURATION`, `QUOTE_DISPLAY_TIME`
- Audio: `TTS_ENGINE`, `VOICE_RATE`, `VOICE_VOLUME`, `VOICE_TONES`
- System: `DEBOUNCE_TIME`, `DEBUG_MODE`, `SHOW_FPS`


## 12. Code Excerpts (Annotated)
### 12.1 Training Model (train_fer_custom.py)
```python
def build_compact_model(image_size: int = 224, num_classes: int = NUM_CLASSES, alpha: float = 0.5,
                        dropout: float = 0.2, base_trainable: bool = False) -> tf.keras.Model:
    base = tf.keras.applications.MobileNetV2(
        input_shape=(image_size, image_size, 3),
        include_top=False,
        weights='imagenet',
        alpha=alpha
    )
    base.trainable = base_trainable
    inputs = tf.keras.Input(shape=(image_size, image_size, 3))
    x = base(inputs, training=False)
    x = tf.keras.layers.GlobalAveragePooling2D()(x)
    if dropout and dropout > 0:
        x = tf.keras.layers.Dropout(dropout)(x)
    outputs = tf.keras.layers.Dense(num_classes, activation='softmax', dtype='float32')(x)
    return tf.keras.Model(inputs, outputs, name='fer_mobilenetv2_compact')
```

### 12.2 Dataset Builder (fer_data.py)
```python
def build_fer2013_datasets(csv_path: str, batch_size: int = 64, image_size: int = 224,
                            use_public_as_val: bool = True):
    ...
    train_ds = _build_ds(train_pixels, train_labels, batch_size, image_size, shuffle=True, augment=True)
    val_ds = _build_ds(val_pixels, val_labels, batch_size, image_size, shuffle=False, augment=False)
    return train_ds, val_ds, info
```

### 12.3 Hybrid Fusion (hybrid_emotion.py)
```python
def hybrid_predict_proba(image_bgr, deepface_emotions=None, mode=None, weight_pretrained=None, threshold=None):
    pre_vec = _deepface_emotions_to_vector(deepface_emotions or {})
    cust_vec = _predict_custom(image_bgr)
    if m == 'weighted':
        fused = _fuse_weighted(pre_vec, cust_vec, w)
    elif m == 'agreement':
        fused = _fuse_agreement(pre_vec, cust_vec)
    else:
        fused = _fuse_dynamic(pre_vec, cust_vec, w, th)
    idx = int(np.argmax(fused))
    return _CLASS_NAMES[idx], float(fused[idx]), fused
```

### 12.4 Vision Processing (vision_processor_clean.py)
```python
# ROI-first DeepFace call with skip backend
result = DeepFace.analyze(
    face_roi_norm,
    actions=['emotion'],
    detector_backend='skip',
    enforce_detection=False,
    silent=True
)
```

[Figure 6: Training curves – Add image here]
[Figure 7: GUI screenshot – Add image here]


## 13. Conclusion
MirrorJudge demonstrates a practical, modular, and extensible real-time emotion recognition application using a hybrid of pretrained DeepFace analysis and a compact Keras classifier. The presented report covers end-to-end aspects—data, algorithms, training, evaluation, persistence, runtime, issues, and improvements—and provides clear paths for adding classical ML baselines, metrics dashboards, and performance optimizations.
