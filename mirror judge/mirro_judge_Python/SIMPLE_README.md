# المرآة الذكية البسيطة - Simple Smart Mirror

## نظرة عامة | Overview

هذه نسخة مبسطة من المرآة الذكية بدون تأثيرات بصرية معقدة، مع التركيز على الوظائف الأساسية والاستقرار.

This is a simplified version of the Smart Mirror without complex visual effects, focusing on core functionality and stability.

## ✨ الميزات | Features

### 🎭 كشف المشاعر | Emotion Detection
- كشف الوجه باستخدام OpenCV
- تحليل المشاعر باستخدام DeepFace
- عرض المشاعر باللغتين العربية والإنجليزية
- مؤشر الثقة في الكشف

### 💬 الردود الفلسفية | Philosophical Responses
- ردود باللغة العربية والإنجليزية
- تنوع في الردود لكل مشاعر
- عرض الردود على الشاشة

### 🔊 الصوت | Voice Output
- تحويل النص إلى كلام
- دعم اللغة العربية والإنجليزية
- إعدادات صوت قابلة للتخصيص
- معالجة أخطاء الصوت

### 🖥️ الواجهة البسيطة | Simple Interface
- تصميم نظيف وبسيط
- أزرار تحكم واضحة
- عرض حالة النظام
- بدون تأثيرات بصرية معقدة

## 🚀 كيفية التشغيل | How to Run

### الطريقة السريعة | Quick Method
```bash
# انقر مرتين على الملف
run_simple_mirror.bat
```

### من سطر الأوامر | Command Line
```bash
python simple_main.py
```

## 🎮 التحكم | Controls

### أزرار الواجهة | Interface Buttons
- **تشغيل الكاميرا**: بدء كشف المشاعر
- **إيقاف الكاميرا**: إيقاف الكشف
- **خروج**: إغلاق التطبيق

### اختصارات لوحة المفاتيح | Keyboard Shortcuts
- **Alt+F4**: إغلاق التطبيق
- **Escape**: إغلاق التطبيق

## 🔧 حل المشاكل | Troubleshooting

### مشكلة الكاميرا | Camera Issues
```bash
# تحقق من الكاميرا
python -c "import cv2; cap = cv2.VideoCapture(0); print('Camera OK' if cap.isOpened() else 'Camera Error'); cap.release()"
```

### مشكلة الصوت | Voice Issues
```bash
# تحقق من مكتبة الصوت
python -c "import pyttsx3; engine = pyttsx3.init(); print('Voice OK'); engine.say('Test'); engine.runAndWait()"
```

### مشكلة الردود | Response Issues
```bash
# اختبار الردود
python responses.py
```

### مشكلة كشف المشاعر | Emotion Detection Issues
```bash
# اختبار كشف المشاعر
python vision_processor.py
```

## ⚙️ الإعدادات | Configuration

### في ملف config.py | In config.py

#### إعدادات الكاميرا | Camera Settings
```python
CAMERA_INDEX = 0          # فهرس الكاميرا
FRAME_WIDTH = 1280        # عرض الإطار
FRAME_HEIGHT = 720        # ارتفاع الإطار
```

#### إعدادات الصوت | Voice Settings
```python
VOICE_ENABLED = True      # تمكين الصوت
VOICE_RATE = 120         # سرعة الكلام
VOICE_VOLUME = 0.8       # مستوى الصوت
```

#### إعدادات كشف المشاعر | Emotion Detection Settings
```python
EMOTION_DETECTION_INTERVAL = 0.5  # فترة الكشف
CONFIDENCE_THRESHOLD = 0.6        # حد الثقة
DEBOUNCE_TIME = 3                 # وقت التأخير
```

## 📁 الملفات | Files

```
mirror_judge2/
├── simple_main.py              # الملف الرئيسي البسيط
├── simple_mirror_gui.py        # الواجهة البسيطة
├── vision_processor.py         # معالج الرؤية
├── responses.py               # مولد الردود (محدث)
├── voice_output.py            # مخرجات الصوت
├── config.py                  # الإعدادات (محدث)
├── run_simple_mirror.bat      # ملف التشغيل السريع
└── SIMPLE_README.md           # هذا الملف
```

## 🎯 الميزات المحسنة | Enhanced Features

### 1. معالجة أخطاء الصوت | Voice Error Handling
- كشف أخطاء الصوت تلقائياً
- عرض النص في حالة فشل الصوت
- إعدادات صوت مبسطة

### 2. ردود باللغة العربية | Arabic Responses
- ردود فلسفية باللغة العربية
- دعم النص العربي في الواجهة
- عرض المشاعر بالعربية والإنجليزية

### 3. واجهة مستقرة | Stable Interface
- تصميم بسيط وموثوق
- أزرار تحكم واضحة
- معالجة أخطاء شاملة

### 4. أداء محسن | Improved Performance
- استهلاك ذاكرة أقل
- معدل إطارات مستقر
- كشف مشاعر أكثر دقة

## 🔍 اختبار النظام | System Testing

### اختبار شامل | Full Test
```bash
# تشغيل جميع الاختبارات
python -c "
import cv2, pyttsx3
from responses import ResponseGenerator
from vision_processor import VisionProcessor

print('Testing camera...')
cap = cv2.VideoCapture(0)
print('Camera:', 'OK' if cap.isOpened() else 'ERROR')
cap.release()

print('Testing voice...')
try:
    engine = pyttsx3.init()
    print('Voice: OK')
except:
    print('Voice: ERROR')

print('Testing responses...')
resp = ResponseGenerator()
print('Responses:', 'OK' if resp.get_response('happy') else 'ERROR')

print('Testing vision...')
vision = VisionProcessor()
print('Vision: OK')
"
```

## 📊 الأداء المتوقع | Expected Performance

- **معدل الإطارات**: 25-30 FPS
- **زمن الاستجابة**: < 200ms
- **استهلاك الذاكرة**: ~150MB
- **استهلاك المعالج**: ~10-20%
- **دقة كشف المشاعر**: ~80-90%

## 🆘 الدعم | Support

### مشاكل شائعة | Common Issues

1. **الكاميرا لا تعمل**
   - تحقق من توصيل الكاميرا
   - جرب فهرس كاميرا مختلف في config.py

2. **الصوت لا يعمل**
   - تحقق من مكبرات الصوت
   - جرب تغيير TTS_ENGINE في config.py

3. **الردود لا تظهر**
   - تحقق من ملف responses.py
   - فعل DEBUG_MODE في config.py

4. **كشف المشاعر غير دقيق**
   - تحسين الإضاءة
   - تقليل CONFIDENCE_THRESHOLD

## 🔄 التحديثات المستقبلية | Future Updates

- [ ] دعم المزيد من اللغات
- [ ] تحسين دقة كشف المشاعر
- [ ] إضافة المزيد من الردود
- [ ] واجهة إعدادات مرئية
- [ ] حفظ إحصائيات المشاعر

---

**استمتع بالمرآة الذكية البسيطة! 🪞**

**Enjoy the Simple Smart Mirror! 🪞**
