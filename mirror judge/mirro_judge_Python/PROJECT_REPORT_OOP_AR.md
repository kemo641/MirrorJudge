# MirrorJudge – تقرير تقني عربي شامل (OOP)

## بيانات المقرر
- المقرر: البرمجة كائنية التوجه (Object-Oriented Programming)
- الطلاب:
  - ١.عبدالكريم خالد الميثالي
  - ٢.نصرالدين المغدي
  - ٣.عبدالرحمن شرهان
- التاريخ: [أدخل التاريخ]

---

## 1) نظرة عامة على المشروع وتدفق البيانات
MirrorJudge هو تطبيق "مرآة ذكية" للتعرّف على الانفعالات الوجهية في الزمن الحقيقي، يعرض نتائج الانفعال ويستجيب باقتباسات صوتية/نصية. يعتمد على:
- DeepFace لاستخراج احتمالات المشاعر مباشرة من الوجه.
- نموذج مخصص صغير (Keras/TF) مبني على MobileNetV2 ومدرَّب على FER‑2013.
- وحدة دمج هجينة تجمع مخرجات النموذجين للوصول إلى قرار نهائي أكثر ثباتًا.

خط الأنابيب:
1. التقاط إطار من الكاميرا.
2. كشف الوجه عبر OpenCV واستخراج ROI (أكبر وجه).
3. تحليل الانفعال:
   - DeepFace على ROI (مع `detector_backend='skip'` عند توفر ROI).
   - النموذج المخصص إذا كان محفوظًا محليًا.
4. دمج النتائج (Weighted/Agreement/Dynamic) وإخراج التصنيف والثقة.
5. عرض النتيجة في الواجهة وإخراج صوتي (TTS) عند الحاجة.

---

## 2) البيانات والمعالجة المسبقة (FER‑2013)
- المصدر: ملف CSV يحوي الأعمدة: `emotion`, `pixels`, `Usage`.
- الأصناف: `angry, disgust, fear, happy, sad, surprise, neutral` (عددها 7).
- التقسيم:
  - Training → للتدريب.
  - PublicTest → للتحقق (validation).
  - PrivateTest → يمكن استخدامه كاختبار نهائي (اختياري).
- في `fer_data.py` تتم المعالجة:
  - تحويل سلسلة `pixels` إلى صورة 48×48 رمادية.
  - تكرار القناة إلى 3 قنوات.
  - تغيير الحجم إلى 224×224.
  - التطبيع إلى المجال [-1, 1] بما يتوافق مع MobileNetV2.
  - تعزيز خفيف على التدريب: `random_flip_left_right`.

مقتطف (تبسيط):
```python
img = arr.reshape(48, 48)
img = np.stack([img, img, img], axis=-1)
img = tf.image.resize(img, (image_size, image_size), method='bilinear').numpy()
img = (img / 127.5) - 1.0
```

---

## 3) الخوارزميات والبنية النموذجية
### 3.1 كشف الوجوه (OpenCV)
- استخدام Haar Cascade لاستخراج الوجوه من الإطار الرمادي.
- اختيار أكبر مستطيل كـ ROI لإعطاء DeepFace صورة وجه دقيقة وتقليل الأخطاء.

### 3.2 التعرف على الانفعال (DeepFace)
- الاستدعاء: `DeepFace.analyze(..., actions=['emotion'])`.
- عند توفر ROI، نستخدم `detector_backend='skip'` لتجاوز الكشف مرة أخرى.
- آليات التراجع متاحة (opencv/mtcnn/retinaface) بحسب التهيئة.

### 3.3 النموذج المخصص (Keras MobileNetV2)
- قاعدة MobileNetV2 بوزن ImageNet، بدون الرأس، ومجمّدة افتراضيًا.
- رأس بسيط: GAP → Dropout → Dense(7, softmax). مُدخلات 224×224.
- تم البناء في `train_fer_custom.py` بالدالة `build_compact_model(...)`.

مقتطف مبسَّط:
```python
base = tf.keras.applications.MobileNetV2(include_top=False, weights='imagenet', alpha=0.5)
# ... GAP -> Dropout -> Dense(NUM_CLASSES, 'softmax')
```

### 3.4 الدمج الهجين (hybrid_emotion.py)
- الأصناف ثابتة بالترتيب.
- الأوضاع:
  - Weighted: `fused = w * pre + (1 - w) * custom`
  - Agreement: اختيار التوزيع ذو القمة الأعلى عند اختلاف النتيجتين.
  - Dynamic: إذا كانت ثقة DeepFace أقل من العتبة → نستخدم المخصص، وإلا ندمج موزونًا.
- الإخراج: الوسم النهائي والثقة (والمتجه الكامل عند الحاجة).

---

## 4) التدريب: المراحل والخطوات العملية
ملف التدريب الرئيسي: `train_fer_custom.py`

1. تهيئة المسرّعات (اختياري):
   - تمكين النمو الدينامي للذاكرة على GPU، mixed precision، XLA/TF32 حيثما أمكن.
2. بناء مجموعات البيانات:
   - `build_fer2013_datasets(csv_path, batch, image_size, use_public_as_val=True)`
   - Training مع تعزيز؛ Validation بدون تعزيز.
3. بناء النموذج:
   - `build_compact_model(image_size=224, num_classes=7, alpha=0.5, dropout=0.2, base_trainable=False)`
   - خيار تنعيم دقيق (Fine-tuning): `--unfreeze_last N` لفتح آخر N طبقة من قاعدة MobileNetV2.
4. التجميع:
   - Optimizer: Adam (`--lr` افتراضي 3e-4)
   - Loss: Sparse Categorical Crossentropy
   - Metrics: Accuracy
5. الاستدعاءات (Callbacks):
   - `ModelCheckpoint` على `val_accuracy` مع `save_best_only=True` لحفظ أفضل وزن إلى المسار المحدد.
   - `EarlyStopping` باسترجاع أفضل الأوزان.
   - `ReduceLROnPlateau` لتخفيض التعلم عند ثبات الأداء.
6. التنفيذ:
   - `model.fit(train_ds, validation_data=val_ds, epochs=...)`
7. التقييم:
   - `model.evaluate(val_ds)` وطباعة `{val_loss, val_accuracy}` كـ JSON.
8. الحفظ النهائي:
   - `model.save(args.model_out)` الافتراضي مأخوذ من `config.CUSTOM_MODEL_PATH`.

أمر نموذجي:
```bash
python train_fer_custom.py --csv path/to/fer2013.csv \
  --epochs 20 --batch 64 --image_size 224 \
  --alpha 0.5 --dropout 0.2 --unfreeze_last 0
```

نصائح عملية:
- إذا ارتفعت `val_loss` مع ثبات/انخفاض `val_accuracy` → خفّض `lr` أو زد `dropout`.
- عند نقص التعميم، جرّب فتح عدد قليل من طبقات القاعدة (`--unfreeze_last`).

---

## 5) الاختبار والتقييم
- أثناء التدريب: مراقبة `val_accuracy` و`val_loss` على مجموعة التحقق PublicTest.
- يُنصح بإضافة:
  - مصفوفة التباس (Confusion Matrix) لكل الأصناف.
  - مقاييس لكل فئة: Precision/Recall/F1.
  - منحنيات PR/ROC عند الحاجة.
- للاختبار الواقعي: تشغيل التطبيق، التحقق من الثبات والكمون (latency) والسلاسة.

---

## 6) حفظ النموذج وتحميله أثناء التشغيل
- المسار الافتراضي في `config.py`:
  - `CUSTOM_MODEL_PATH = "models/fer_mobilenetv2_compact.h5"`
- الحفظ أثناء التدريب يتم عبر:
  - `ModelCheckpoint` (أفضل الأوزان)
  - ثم `model.save(...)` كضمان أخير.
- التحميل وقت التشغيل (Lazy Loading) في `hybrid_emotion.py`:
  - لا يتم استيراد TensorFlow إلا إذا كان ملف `.h5` موجودًا.

مقتطف تبسيطي:
```python
from tensorflow.keras.models import load_model
_CUSTOM_MODEL = load_model(config.CUSTOM_MODEL_PATH, compile=False)
```

---

## 7) الاستخدام بعد الحفظ (التنبؤ الزمن الحقيقي)
خطوات inference للنموذج المخصص:
1. إدخال صورة BGR (من الكاميرا).
2. تحويل إلى RGB وتغيير الحجم إلى 224×224.
3. التطبيع إلى [-1, 1] ثم إضافة بُعد الدفعة.
4. `model.predict(x)` لإخراج متجه احتمالات (7 قيم).
5. دمج مع DeepFace بحسب وضع الدمج المحدد في `config`.
6. استخراج الوسم النهائي والثقة وإظهارها للمستخدم.

مقتطف المعالجة:
```python
img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
img_resized = cv2.resize(img_rgb, (224, 224), interpolation=cv2.INTER_LINEAR)
img_resized = (img_resized / 127.5) - 1.0
img_resized = np.expand_dims(img_resized, axis=0)
```

واجهات برمجية مختصرة:
- `hybrid_emotion.hybrid_predict(image_bgr)` → يعيد الوسم النهائي.
- `hybrid_emotion.hybrid_predict_proba(image_bgr)` → `(label, confidence, vector)`.

---

## 8) التعامل مع قواعد البيانات
- الوضع الحالي في المستودع: لا توجد قاعدة بيانات مفعَّلة. البيانات التدريبية تأتي من CSV، والنموذج يُحفظ كملف `.h5`.
- في حال الحاجة للتخزين:
  - **SQLite (محلي)**: لحفظ الاقتباسات/الإحصاءات دون خادم.
  - **PostgreSQL/MySQL**: عند الحاجة لتعدد المستخدمين أو سجلات كبيرة.
  - **MongoDB**: مرن للوثائق (اقتباسات/إعدادات متنوعة).

تصميم مقترح سريع (SQLite):
```python
import sqlite3
conn = sqlite3.connect('app.db')
cur = conn.cursor()
cur.execute("CREATE TABLE IF NOT EXISTS quotes(id INTEGER PRIMARY KEY, emotion TEXT, text TEXT)")
cur.execute("INSERT INTO quotes(emotion, text) VALUES(?, ?)", (label, quote))
conn.commit()
```

أفضل الممارسات:
- فصل طبقة الوصول للبيانات (DAO/Repository) عن المنطق التجاري.
- ترحيلات (migrations) بسيطة عند تغيير المخطط.
- فهارس على الأعمدة المستعلام عنها بكثرة.

---

## 9) الإعدادات التقنية (config.py)
- **الهجين**: `HYBRID_ENABLED`, `HYBRID_FUSION_MODE`, `HYBRID_WEIGHT_PRETRAINED`, `HYBRID_CONF_THRESHOLD`.
- **الموديل**: `CUSTOM_MODEL_PATH` لمسار الحفظ/التحميل.
- **الكاميرا**: `CAMERA_INDEX`, `FRAME_WIDTH`, `FRAME_HEIGHT`, `FPS`.
- **الواجهة**: ألوان الانفعال، وضع ملء الشاشة، إعدادات النص.
- **النظام**: `DEBOUNCE_TIME`, `DEBUG_MODE`, `SHOW_FPS`.

---

## 10) متطلبات التشغيل وبيئة العمل
- Python 3.9–3.10.
- الحزم الأساسية: OpenCV, DeepFace, TensorFlow (CPU/‏GPU حسب الجهاز), NumPy, PyQt5, pyttsx3, gTTS (اختياري), pygame، وغيرها حسب requirements.txt.
- نظام التشغيل المستهدف: Windows (يعمل على Linux/macOS مع التبعيات المناسبة).

نصائح أداء:
- تفعيل Mixed Precision/XLA عند توفر NVIDIA CUDA.
- تخفيض الدقة أو تقليل تكرار التحليل لزيادة FPS.

---

## 11) تحسينات مقترحة
- إضافة لوحات قياس: مصفوفة التباس، F1 لكل فئة، PR/ROC.
- تصدير النموذج إلى ONNX/‏TensorRT، وتقنيات التقليم/الكمّنة.
- وحدة قواعد بيانات اختيارية للاقتباسات والسجلات.
- اختيار تلقائي للـ backend وفق هدف FPS.

---

## 12) أوامر سريعة وملاحق
- تدريب النموذج:
```bash
python train_fer_custom.py --csv path/to/fer2013.csv --epochs 20 --batch 64 \
  --image_size 224 --alpha 0.5 --dropout 0.2 --unfreeze_last 0
```
- تشغيل التطبيق:
```bash
python main.py
```
- استدعاء برمجي:
```python
label = hybrid_emotion.hybrid_predict(image_bgr)
label, conf, vec = hybrid_emotion.hybrid_predict_proba(image_bgr)
```

[ملاحظة] أضف روابط: (1) رابط مجموعة FER‑2013 على Kaggle، (2) صور المخططات ولقطات الشاشة، عند تجهيزها.
