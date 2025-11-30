# MirrorJudge – شرح عملي عربي (Step-by-Step)

## ما هو المشروع؟
MirrorJudge نظام يتعرّف على الانفعالات الوجهية من الكاميرا بالزمن الحقيقي. يعتمد على:
- DeepFace لاستخراج احتمالات المشاعر مباشرة.
- نموذج مخصص صغير (Keras/TF) مبني على MobileNetV2 ومدرَّب على FER‑2013.
- دمج هجيني بين مخرجات الاثنين لزيادة الثبات والدقة.

الصنفات: `angry, disgust, fear, happy, sad, surprise, neutral`.

---

## كيف يعمل باختصار
1) التقاط إطار من الكاميرا (BGR).
2) كشف الوجه عبر OpenCV واختيار أكبر ROI.
3) تحليل الانفعال:
   - DeepFace على ROI.
   - إن وُجد نموذجنا المخصص على القرص يتم التنبؤ به أيضًا.
4) دمج النتائج (Weighted/Agreement/Dynamic) وإخراج الوسم النهائي والثقة.

الملفات الأساسية:
- `config.py`: إعدادات المشروع (الهجين، المسارات، الكاميرا...).
- `fer_data.py`: بناء بيانات FER‑2013 والمعالجة المسبقة.
- `train_fer_custom.py`: تدريب النموذج المخصص.
- `hybrid_emotion.py`: التحميل الكسول للنموذج المخصص والدمج الهجين مع DeepFace.

---

## المتطلبات
- Python 3.9–3.10.
- مكتبات رئيسية: TensorFlow, OpenCV, NumPy, DeepFace. (إصداراتها تُحدَّد في requirements.txt إن وُجد).

نصيحة: استخدم بيئة افتراضية لتثبيت الحزم.

---

## تحضير البيانات (FER‑2013)
- تحتاج ملف `fer2013.csv` (أعمدة: `emotion, pixels, Usage`).
- التقسيم في الكود:
  - Training → تدريب.
  - PublicTest → تحقق (Validation).
  - PrivateTest → يمكن اعتباره اختبارًا نهائيًا خارجيًا.

المعالجة في `fer_data.py` تقوم بـ:
- تحويل `pixels` إلى صورة 48×48 رمادية، ثم 3 قنوات.
- تغيير الحجم إلى 224×224.
- التطبيع إلى [-1, 1] بما يتوافق مع MobileNetV2.
- تعزيز بسيط (Flip أفقي) على مجموعة التدريب فقط.

---

## تدريب النموذج المخصص خطوة بخطوة
الملف: `train_fer_custom.py`

1) تفعيل المسرعات (اختياريًا): تمكين GPU/mixed precision/XLA إذا كانت متاحة (يتم التعامل معها تلقائيًا في الكود عند وجودها).
2) بناء مجموعات البيانات:
```bash
python train_fer_custom.py --csv path/to/fer2013.csv --epochs 20 --batch 64 --image_size 224 \
  --alpha 0.5 --dropout 0.2 --unfreeze_last 0 --lr 0.0003 --model_out models/fer_mobilenetv2_compact.h5
```
- `--epochs`: عدد الحقب.
- `--batch`: حجم الدفعة.
- `--image_size`: عادة 224 مع MobileNetV2.
- `--alpha`: مقياس عرض الشبكة (0.5 أصغر وأسرع).
- `--dropout`: لمكافحة الإفراط في التعلّم.
- `--unfreeze_last`: لفك آخر N طبقات من قاعدة MobileNetV2 للتنعيم الدقيق (اختياري).
- `--lr`: معدل التعلّم (افتراضي 3e-4).
- `--model_out`: مسار حفظ النموذج (يطابق `config.CUSTOM_MODEL_PATH`).

3) التجميع:
- Optimizer: Adam
- Loss: Sparse Categorical Crossentropy
- Metric: Accuracy

4) الاستدعاءات (Callbacks):
- ModelCheckpoint على `val_accuracy` مع `save_best_only=True`.
- EarlyStopping باسترجاع أفضل الأوزان.
- ReduceLROnPlateau لتخفيض `lr` عند توقف التحسن.

5) التقييم والطباعة:
- في نهاية التدريب تتم طباعة JSON فيه `val_loss` و`val_accuracy`.

6) ناتج التدريب:
- ملف Keras: `models/fer_mobilenetv2_compact.h5` (يمكن تغييره).

نصائح عملية:
- إذا تذبذبت الدقة، جرّب زيادة `epochs` أو تقليل `lr`.
- لتحسين التعميم، جرّب `--unfreeze_last 20` مثلًا مع `lr` أصغر.

---

## الاختبار والتحقق
- يعتمد الملف `train_fer_custom.py` على `PublicTest` كـ Validation.
- للحصول على تقييم إضافي (اختياري): استخدم `PrivateTest` كاختبار نهائي خارجي بنفس المعالجة.
- يُنصح بإضافة مصفوفة التباس ومقاييس لكل فئة إن رغبت بتفاصيل أكثر.

---

## حفظ النموذج وتحميله
- المسار في `config.py`:
```python
CUSTOM_MODEL_PATH = "models/fer_mobilenetv2_compact.h5"
```
- الحفظ داخل سكربت التدريب: `ModelCheckpoint` وأيضًا `model.save(...)` كحفظ نهائي.
- التحميل وقت التشغيل (Lazy) في `hybrid_emotion.py`، حتى لا يتم استيراد TensorFlow إلا عند الحاجة:
```python
from tensorflow.keras.models import load_model
_CUSTOM_MODEL = load_model(config.CUSTOM_MODEL_PATH, compile=False)
```

---

## استخدام النموذج بعد الحفظ (Inference)
مثال برمجي مبسّط للتنبؤ بالصنف:
```python
import cv2
from hybrid_emotion import hybrid_predict, hybrid_predict_proba

img_bgr = cv2.imread("face.jpg")  # أو إطار من الكاميرا
label = hybrid_predict(img_bgr)  # يعيد الوسم النهائي
label, conf, vec = hybrid_predict_proba(img_bgr)  # الوسم، الثقة، والمتجه الكامل
print(label, conf)
```
ملاحظات:
- الدالة تتعامل داخليًا مع DeepFace ومع النموذج المخصص إن كان موجودًا.
- المعالجة المسبقة (224×224 و[-1,1]) تتم داخل المسار الخاص بالنموذج المخصص.

---

## الدمج الهجين بإيجاز
- Weighted: `fused = w * pre + (1 - w) * custom` حيث `w` من `config.HYBRID_WEIGHT_PRETRAINED`.
- Agreement: اختيار التوزيع ذو القمة الأقوى إذا اختلفت النتائج.
- Dynamic: إن كانت ثقة DeepFace أقل من `config.HYBRID_CONF_THRESHOLD` → نستخدم المخصص، وإلا دمج موزون.

تغيير النمط من `config.py`:
```python
HYBRID_FUSION_MODE = "weighted"  # أو agreement أو dynamic
```

---

## التعامل مع قواعد البيانات (اختياري)
- لا توجد قاعدة بيانات فعّالة في الكود حاليًا. البيانات التدريبية من CSV والموديل يُحفظ ملفيًا.
- إن رغبت بتخزين اقتباسات/سجلات:
  - SQLite محليًا مثال سريع:
```python
import sqlite3
conn = sqlite3.connect('app.db')
cur = conn.cursor()
cur.execute("CREATE TABLE IF NOT EXISTS quotes(id INTEGER PRIMARY KEY, emotion TEXT, text TEXT)")
cur.execute("INSERT INTO quotes(emotion, text) VALUES(?, ?)", (label, quote))
conn.commit()
```
- الأفضل إنشاء طبقة وصول بيانات (DAO/Repository) وفصلها عن منطق الواجهة.

---

## أهم إعدادات config.py
- الهجين: `HYBRID_ENABLED`, `HYBRID_FUSION_MODE`, `HYBRID_WEIGHT_PRETRAINED`, `HYBRID_CONF_THRESHOLD`.
- مسار النموذج: `CUSTOM_MODEL_PATH`.
- الكاميرا: `CAMERA_INDEX`, `FRAME_WIDTH`, `FRAME_HEIGHT`, `FPS`.
- النظام: `DEBOUNCE_TIME`, `DEBUG_MODE`, `SHOW_FPS`.

---

## مشاكل شائعة وحلول سريعة
- رسالة خطأ عند تحميل النموذج: تأكد من وجود الملف في `CUSTOM_MODEL_PATH`.
- بطء في التحليل: قلّل تكرار التحليل، أو حجم الإطار، أو استخدم نمط دمج أسرع.
- عدم توافق مكتبات: ثبّت الإصدارات الموصى بها في requirements.txt.

---

## خلاصة
- للتدريب: `train_fer_custom.py` مع مسار `fer2013.csv`.
- للحفظ/التحميل: `.h5` في `models/...` وتحميل كسول في وقت التشغيل.
- للاستخدام: `hybrid_predict` و`hybrid_predict_proba` مباشرة على صورة BGR.
- قاعدة بيانات: غير مستخدمة افتراضيًا؛ يمكن إضافتها بسهولة عند الحاجة.
