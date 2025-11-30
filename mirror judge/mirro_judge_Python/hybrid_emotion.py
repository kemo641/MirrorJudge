import os
import numpy as np
import cv2
import config

_CLASS_NAMES = ['angry', 'disgust', 'fear', 'happy', 'sad', 'surprise', 'neutral']
_CUSTOM_MODEL = None


def _ensure_model_loaded():
    global _CUSTOM_MODEL
    if _CUSTOM_MODEL is None and os.path.exists(config.CUSTOM_MODEL_PATH):
        try:
            # Lazy import TensorFlow only when model exists
            import tensorflow as tf  # noqa: F401
            from tensorflow.keras.models import load_model
            _CUSTOM_MODEL = load_model(config.CUSTOM_MODEL_PATH, compile=False)
        except Exception:
            _CUSTOM_MODEL = None
    return _CUSTOM_MODEL


def get_class_names():
    return list(_CLASS_NAMES)


def _preprocess_bgr_image(img_bgr, target_size=(224, 224)):
    if img_bgr is None:
        return None
    if img_bgr.ndim == 2:
        img_bgr = np.stack([img_bgr] * 3, axis=-1)
    if img_bgr.shape[-1] == 1:
        img_bgr = np.concatenate([img_bgr] * 3, axis=-1)
    img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
    img_resized = cv2.resize(img_rgb, target_size, interpolation=cv2.INTER_LINEAR)
    img_resized = img_resized.astype(np.float32)
    # MobileNetV2 preprocess: scale to [-1, 1]
    img_resized = (img_resized / 127.5) - 1.0
    img_resized = np.expand_dims(img_resized, axis=0)
    return img_resized


def _predict_custom(img_bgr):
    model = _ensure_model_loaded()
    if model is None:
        return None
    x = _preprocess_bgr_image(img_bgr)
    if x is None:
        return None
    preds = model.predict(x, verbose=0)
    preds = np.asarray(preds).reshape(-1)
    s = preds.sum()
    if s > 0:
        preds = preds / s
    return preds


def _deepface_emotions_to_vector(emotions_dict):
    vec = np.zeros(len(_CLASS_NAMES), dtype=np.float32)
    if not isinstance(emotions_dict, dict):
        return vec
    for i, k in enumerate(_CLASS_NAMES):
        v = emotions_dict.get(k, 0.0)
        v = float(v)
        if v > 1.0:
            v = v / 100.0
        vec[i] = v
    s = vec.sum()
    if s > 0:
        vec = vec / s
    return vec

def _compute_deepface_emotions(img_bgr):
    try:
        from deepface import DeepFace
        res = DeepFace.analyze(
            img_bgr,
            actions=['emotion'],
            detector_backend='opencv',
            enforce_detection=False,
            silent=True
        )
        if isinstance(res, list):
            res = res[0]
        return res.get('emotion', {}) if isinstance(res, dict) else {}
    except Exception:
        return {}


def _fuse_weighted(pre_vec, cust_vec, w_pre):
    if cust_vec is None:
        return pre_vec
    return (w_pre * pre_vec) + ((1.0 - w_pre) * cust_vec)


def _fuse_agreement(pre_vec, cust_vec):
    if cust_vec is None:
        return pre_vec
    pre_arg = int(np.argmax(pre_vec))
    cust_arg = int(np.argmax(cust_vec))
    if pre_arg == cust_arg:
        return pre_vec
    if pre_vec[pre_arg] >= cust_vec[cust_arg]:
        return pre_vec
    return cust_vec


def _fuse_dynamic(pre_vec, cust_vec, w_pre, threshold):
    if cust_vec is None:
        return pre_vec
    if float(np.max(pre_vec)) < float(threshold):
        return cust_vec
    return _fuse_weighted(pre_vec, cust_vec, w_pre)


def hybrid_predict(image_bgr, deepface_emotions=None, mode=None, weight_pretrained=None, threshold=None):
    m = mode if mode is not None else getattr(config, 'HYBRID_FUSION_MODE', 'dynamic')
    w = weight_pretrained if weight_pretrained is not None else float(getattr(config, 'HYBRID_WEIGHT_PRETRAINED', 0.7))
    th = threshold if threshold is not None else float(getattr(config, 'HYBRID_CONF_THRESHOLD', 0.55))

    if deepface_emotions is None:
        deepface_emotions = _compute_deepface_emotions(image_bgr)
    pre_vec = _deepface_emotions_to_vector(deepface_emotions or {})
    cust_vec = _predict_custom(image_bgr)

    if m == 'weighted':
        fused = _fuse_weighted(pre_vec, cust_vec, w)
    elif m == 'agreement':
        fused = _fuse_agreement(pre_vec, cust_vec)
    else:
        fused = _fuse_dynamic(pre_vec, cust_vec, w, th)

    idx = int(np.argmax(fused))
    return _CLASS_NAMES[idx]


def hybrid_predict_proba(image_bgr, deepface_emotions=None, mode=None, weight_pretrained=None, threshold=None):
    m = mode if mode is not None else getattr(config, 'HYBRID_FUSION_MODE', 'dynamic')
    w = weight_pretrained if weight_pretrained is not None else float(getattr(config, 'HYBRID_WEIGHT_PRETRAINED', 0.7))
    th = threshold if threshold is not None else float(getattr(config, 'HYBRID_CONF_THRESHOLD', 0.55))

    pre_vec = _deepface_emotions_to_vector(deepface_emotions or {})
    cust_vec = _predict_custom(image_bgr)

    if m == 'weighted':
        fused = _fuse_weighted(pre_vec, cust_vec, w)
    elif m == 'agreement':
        fused = _fuse_agreement(pre_vec, cust_vec)
    else:
        fused = _fuse_dynamic(pre_vec, cust_vec, w, th)

    idx = int(np.argmax(fused))
    conf = float(fused[idx]) if fused.size > 0 else 0.0
    return _CLASS_NAMES[idx], conf, fused
