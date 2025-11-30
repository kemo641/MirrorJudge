"""
Vision Module for MirrorJudge (Clean)
Robust face detection and emotion recognition using OpenCV + DeepFace
"""

import cv2
import numpy as np
from collections import deque
import threading
import time
from deepface import DeepFace
import config
import hybrid_emotion


class VisionProcessor:
    """
    Processes video frames to detect faces and analyze emotions.
    Uses DeepFace for emotion recognition with frame smoothing.
    """

    def __init__(self):
        self.camera = None
        self.is_running = False

        # Emotion smoothing
        self.emotion_buffer = deque(maxlen=config.EMOTION_SMOOTHING_FRAMES)
        self.current_emotion = "neutral"
        self.emotion_confidence = 0.0

        # Fast face detector (Haar)
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )

        # Async analysis control
        self.analysis_lock = threading.Lock()
        self.last_analysis_time = 0.0
        self.analyzing = False

        # Latest state
        self.latest_frame = None
        self.face_detected = False
        self.face_location = None  # (x, y, w, h)

        if config.DEBUG_MODE:
            print("[VisionProcessor(clean)] Initialized")

    def start_camera(self, camera_index=config.CAMERA_INDEX):
        try:
            self.camera = cv2.VideoCapture(camera_index)
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)
            self.camera.set(cv2.CAP_PROP_FPS, config.FPS)

            if not self.camera.isOpened():
                raise Exception("Could not open camera")

            self.is_running = True
            if config.DEBUG_MODE:
                print(f"[VisionProcessor(clean)] Camera started (index: {camera_index})")
            return True
        except Exception as e:
            print(f"[VisionProcessor(clean)] Error starting camera: {e}")
            return False

    def stop_camera(self):
        self.is_running = False
        if self.camera:
            self.camera.release()
            if config.DEBUG_MODE:
                print("[VisionProcessor(clean)] Camera stopped")

    def detect_face(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.equalizeHist(gray)
        faces = self.face_cascade.detectMultiScale(
            gray, scaleFactor=1.05, minNeighbors=3, minSize=(60, 60)
        )
        if len(faces) > 0:
            largest_face = max(faces, key=lambda r: r[2] * r[3])
            return True, largest_face
        return False, None

    def analyze_emotion_async(self, frame):
        if self.analyzing:
            return
        now = time.time()
        if (now - self.last_analysis_time) < config.EMOTION_DETECTION_INTERVAL:
            return
        self.analyzing = True
        self.last_analysis_time = now
        t = threading.Thread(target=self._analyze_emotion_thread, args=(frame.copy(),), daemon=True)
        t.start()

    def _analyze_emotion_thread(self, frame):
        try:
            result = None
            used_backend = None
            last_error = None
            image_for_custom = frame

            # 1) Try cropped ROI (skip backend) for better precision if we have a recent face box
            roi_tried = False
            with self.analysis_lock:
                roi = self.face_location
            if roi is not None:
                try:
                    x, y, w, h = roi
                    mx, my = int(w * 0.1), int(h * 0.1)
                    x0 = max(0, x - mx); y0 = max(0, y - my)
                    x1 = min(frame.shape[1], x + w + mx); y1 = min(frame.shape[0], y + h + my)
                    face_roi = frame[y0:y1, x0:x1]
                    if face_roi.size > 0:
                        # Normalize ROI brightness/contrast
                        ycrcb = cv2.cvtColor(face_roi, cv2.COLOR_BGR2YCrCb)
                        ych, cr, cb = cv2.split(ycrcb)
                        y_eq = cv2.equalizeHist(ych)
                        face_roi_norm = cv2.cvtColor(cv2.merge((y_eq, cr, cb)), cv2.COLOR_YCrCb2BGR)
                        image_for_custom = face_roi_norm

                        result = DeepFace.analyze(
                            face_roi_norm,
                            actions=['emotion'],
                            detector_backend='skip',
                            enforce_detection=False,
                            silent=True
                        )
                        used_backend = 'skip(ROI)'
                        roi_tried = True
                        if config.DEBUG_MODE:
                            print("[VisionProcessor(clean)] backend: skip(ROI)")
                except Exception as e:
                    last_error = e
                    result = None

            # 2) Fallback to full-frame with robust backends
            if result is None:
                for backend in ['retinaface', 'mtcnn', 'opencv']:
                    try:
                        result = DeepFace.analyze(
                            frame,
                            actions=['emotion'],
                            detector_backend=backend,
                            enforce_detection=False,
                            silent=True
                        )
                        used_backend = backend
                        if config.DEBUG_MODE:
                            print(f"[VisionProcessor(clean)] backend: {backend}")
                        break
                    except Exception as e:
                        last_error = e
                        continue
                if result is None:
                    raise last_error if last_error else Exception("DeepFace analyze failed")

            # Normalize result
            if isinstance(result, list):
                result = result[0]

            emotions = result['emotion']
            dominant_emotion = result['dominant_emotion']

            if getattr(config, 'HYBRID_ENABLED', False):
                # Use hybrid fusion between DeepFace probs and custom Keras model
                label, fused_conf, _ = hybrid_emotion.hybrid_predict_proba(
                    image_for_custom,
                    deepface_emotions=emotions,
                    mode=getattr(config, 'HYBRID_FUSION_MODE', 'dynamic'),
                    weight_pretrained=float(getattr(config, 'HYBRID_WEIGHT_PRETRAINED', 0.7)),
                    threshold=float(getattr(config, 'HYBRID_CONF_THRESHOLD', 0.55))
                )
                dominant_emotion = label
                confidence = float(fused_conf)
            else:
                # DeepFace-only with neutral-bias mitigation
                dominant_prob = emotions[dominant_emotion]
                if str(dominant_emotion).lower() == 'neutral':
                    sorted_items = sorted(emotions.items(), key=lambda kv: kv[1], reverse=True)
                    if len(sorted_items) > 1:
                        second_emotion, second_prob = sorted_items[1]
                        if second_emotion.lower() != 'neutral' and second_prob >= 35.0 and (dominant_prob - second_prob) < 20.0:
                            dominant_emotion = second_emotion
                            dominant_prob = second_prob
                confidence = float(dominant_prob) / 100.0

            # Save smoothed emotion and update face region from DeepFace
            with self.analysis_lock:
                self.emotion_buffer.append({'emotion': dominant_emotion, 'confidence': confidence})
                self._update_smoothed_emotion()

                region = result.get('region') if isinstance(result, dict) else None
                if region:
                    rx = int(region.get('x', 0)); ry = int(region.get('y', 0))
                    rw = int(region.get('w', 0)); rh = int(region.get('h', 0))
                    if rw > 0 and rh > 0:
                        self.face_detected = True
                        self.face_location = (rx, ry, rw, rh)

            if config.DEBUG_MODE:
                print(f"[VisionProcessor(clean)] Detected: {dominant_emotion} ({confidence:.2f}) via {used_backend}")

        except Exception as e:
            if config.DEBUG_MODE:
                print(f"[VisionProcessor(clean)] Emotion analysis error: {e}")
        finally:
            self.analyzing = False

    def _update_smoothed_emotion(self):
        if not self.emotion_buffer:
            return
        votes = {}
        for entry in self.emotion_buffer:
            votes[entry['emotion']] = votes.get(entry['emotion'], 0.0) + entry['confidence']
        if votes:
            smoothed = max(votes, key=votes.get)
            avg_conf = votes[smoothed] / len(self.emotion_buffer)
            self.current_emotion = smoothed
            self.emotion_confidence = avg_conf

    def get_frame(self):
        if not self.camera or not self.is_running:
            return False, None, False, "neutral", 0.0
        ret, frame = self.camera.read()
        if not ret:
            return False, None, False, "neutral", 0.0

        # Mirror
        frame = cv2.flip(frame, 1)

        # Face detect (fast)
        face_detected, face_location = self.detect_face(frame)
        self.face_detected = face_detected
        self.face_location = face_location
        self.latest_frame = frame.copy()

        # Trigger async emotion analysis
        self.analyze_emotion_async(frame)

        # Read current smoothed emotion
        with self.analysis_lock:
            emotion = self.current_emotion
            confidence = self.emotion_confidence

        return True, frame, face_detected, emotion, confidence

    def draw_debug_info(self, frame):
        if self.face_detected and self.face_location is not None:
            x, y, w, h = self.face_location
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
        text = f"{self.current_emotion.upper()} ({self.emotion_confidence:.2f})"
        cv2.putText(frame, text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        return frame

    def get_current_emotion(self):
        with self.analysis_lock:
            return self.current_emotion, self.emotion_confidence

    def reset_emotion_buffer(self):
        with self.analysis_lock:
            self.emotion_buffer.clear()
            if config.DEBUG_MODE:
                print("[VisionProcessor(clean)] Emotion buffer reset")


if __name__ == "__main__":
    print("=== MirrorJudge Vision Processor Test ===")
    print("Press 'q' to quit\n")

    processor = VisionProcessor()
    if not processor.start_camera():
        print("Failed to start camera!")
        exit(1)

    print("Camera started. Detecting emotions...")
    try:
        while True:
            success, frame, face_detected, emotion, confidence = processor.get_frame()
            if success:
                frame = processor.draw_debug_info(frame)
                cv2.imshow("Vision Processor Test", frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
            else:
                print("Failed to get frame")
                break
    finally:
        processor.stop_camera()
        cv2.destroyAllWindows()
        print("\nTest completed.")
