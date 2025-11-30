"""
Vision Module for MirrorJudge
Handles face detection and emotion recognition using OpenCV and DeepFace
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
        """Initialize the vision processor"""
        self.camera = None
        self.is_running = False
        
        # Enhanced emotion smoothing system
        self.emotion_buffer = deque(maxlen=config.EMOTION_SMOOTHING_FRAMES)
        self.current_emotion = "neutral"
        self.emotion_confidence = 0.0
        self.emotion_history = deque(maxlen=20)  # Longer history for trend analysis
        self.emotion_transition_speed = 0.15  # Smooth transition factor
        self.last_stable_emotion = "neutral"
        self.emotion_stability_counter = 0
        self.min_stability_frames = 3
        
        # Face detection cascade (faster than DeepFace for real-time detection)
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        
        # Threading for async emotion analysis
        self.analysis_lock = threading.Lock()
        self.last_analysis_time = 0
        self.analyzing = False
        
        # Latest frame data
        self.latest_frame = None
        self.face_detected = False
        self.face_location = None
        
        if config.DEBUG_MODE:
            print("[VisionProcessor] Initialized")
    
    def start_camera(self, camera_index=config.CAMERA_INDEX):
        """
        Start the webcam capture
        
        Args:
            camera_index (int): Camera device index
            
        Returns:
            bool: True if camera started successfully
        """
        try:
            self.camera = cv2.VideoCapture(camera_index)
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)
            self.camera.set(cv2.CAP_PROP_FPS, config.FPS)
            
            if not self.camera.isOpened():
                raise Exception("Could not open camera")
            
            self.is_running = True
            
            if config.DEBUG_MODE:
                print(f"[VisionProcessor] Camera started (index: {camera_index})")
            
            return True
            
        except Exception as e:
            print(f"[VisionProcessor] Error starting camera: {e}")
            return False
    
    def stop_camera(self):
        """Stop the webcam capture"""
        self.is_running = False
        if self.camera:
            self.camera.release()
            if config.DEBUG_MODE:
                print("[VisionProcessor] Camera stopped")
    
    def detect_face(self, frame):
        """
        Detect face in the frame using Haar Cascade
        
        Args:
            frame (numpy.ndarray): Input frame
            
        Returns:
            tuple: (face_detected, face_location)
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.equalizeHist(gray)
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.03,  # More precise scaling
            minNeighbors=5,    # Better noise reduction
            minSize=(80, 80),  # Larger minimum face size
            maxSize=(400, 400), # Maximum face size limit
            flags=cv2.CASCADE_SCALE_IMAGE
        )
        
        if len(faces) > 0:
            # Return the largest face
            largest_face = max(faces, key=lambda rect: rect[2] * rect[3])
            return True, largest_face
        
        return False, None
    
    def analyze_emotion_async(self, frame):
        """
        Analyze emotion in a separate thread to avoid blocking
        
        Args:
            frame (numpy.ndarray): Frame containing a face
        """
        if self.analyzing:
            return
        
        current_time = time.time()
        if current_time - self.last_analysis_time < config.EMOTION_DETECTION_INTERVAL:
            return
        
        self.analyzing = True
        self.last_analysis_time = current_time
        
        # Run analysis in thread
        thread = threading.Thread(target=self._analyze_emotion_thread, args=(frame.copy(),))
        thread.daemon = True
        thread.start()
    
    def _analyze_emotion_thread(self, frame):
        """
        Thread worker for emotion analysis
        
        Args:
            frame (numpy.ndarray): Frame to analyze
        """
        try:
            result = None
            used_backend = None
            last_error = None
            image_for_custom = frame

            # 1) Try cropped ROI with 'skip' for precision
            if self.face_location is not None:
                try:
                    x, y, w, h = self.face_location
                    mx = int(w * 0.1)
                    my = int(h * 0.1)
                    x0 = max(0, x - mx)
                    y0 = max(0, y - my)
                    x1 = min(frame.shape[1], x + w + mx)
                    y1 = min(frame.shape[0], y + h + my)
                    face_roi = frame[y0:y1, x0:x1]
                    if face_roi.size > 0:
                        # Enhanced image preprocessing for better emotion detection
                        # Convert to YCrCb for better lighting normalization
                        ycrcb = cv2.cvtColor(face_roi, cv2.COLOR_BGR2YCrCb)
                        y_channel, cr, cb = cv2.split(ycrcb)
                        
                        # Apply CLAHE (Contrast Limited Adaptive Histogram Equalization)
                        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
                        y_eq = clahe.apply(y_channel)
                        
                        # Merge channels and convert back
                        ycrcb_eq = cv2.merge((y_eq, cr, cb))
                        face_roi_norm = cv2.cvtColor(ycrcb_eq, cv2.COLOR_YCrCb2BGR)
                        image_for_custom = face_roi_norm
                        
                        # Apply slight Gaussian blur to reduce noise
                        face_roi_norm = cv2.GaussianBlur(face_roi_norm, (3, 3), 0)

                        result = DeepFace.analyze(
                            face_roi_norm,
                            actions=['emotion'],
                            detector_backend='skip',
                            enforce_detection=False,
                            silent=True
                        )
                        used_backend = 'skip(ROI)'
                        if config.DEBUG_MODE:
                            print("[VisionProcessor] DeepFace backend used: skip (cropped ROI)")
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
                            print(f"[VisionProcessor] DeepFace backend used: {backend}")
                        break
                    except Exception as e:
                        last_error = e
                        continue
                if result is None:
                    raise last_error if last_error else Exception("DeepFace analyze failed")

            # Normalize result to dict
            if isinstance(result, list):
                result = result[0]

            # 3) Extract emotion using hybrid fusion if enabled
            emotions = result['emotion']
            dominant_emotion = result['dominant_emotion']
            if getattr(config, 'HYBRID_ENABLED', False):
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
                dominant_prob = emotions[dominant_emotion]
                if dominant_emotion.lower() == 'neutral':
                    sorted_items = sorted(emotions.items(), key=lambda kv: kv[1], reverse=True)
                    if len(sorted_items) > 1:
                        second_emotion, second_prob = sorted_items[1]
                        second_lower = second_emotion.lower()
                        if second_lower == 'happy':
                            if second_prob >= 25.0 and (dominant_prob - second_prob) < 30.0:
                                dominant_emotion = second_emotion
                                dominant_prob = second_prob
                        elif second_lower != 'neutral' and second_prob >= 35.0 and (dominant_prob - second_prob) < 20.0:
                            dominant_emotion = second_emotion
                            dominant_prob = second_prob
                confidence = dominant_prob / 100.0

            # 4) Save smoothed emotion and update face region from DeepFace
            with self.analysis_lock:
                self.emotion_buffer.append({'emotion': dominant_emotion, 'confidence': confidence})
                self._update_smoothed_emotion()

                region = result.get('region') if isinstance(result, dict) else None
                if region:
                    rx = int(region.get('x', 0))
                    ry = int(region.get('y', 0))
                    rw = int(region.get('w', 0))
                    rh = int(region.get('h', 0))
                    if rw > 0 and rh > 0:
                        self.face_detected = True
                        self.face_location = (rx, ry, rw, rh)

            if config.DEBUG_MODE:
                print(f"[VisionProcessor] Detected: {dominant_emotion} ({confidence:.2f}) via {used_backend}")

        except Exception as e:
            if config.DEBUG_MODE:
                print(f"[VisionProcessor] Emotion analysis error: {e}")
        finally:
            self.analyzing = False

    def _update_smoothed_emotion(self):
        """
        Advanced emotion smoothing with temporal consistency and smooth transitions
        """
        if not self.emotion_buffer:
            return
            
        # Calculate weighted votes with recency bias
        emotion_votes = {}
        total_weight = 0
        
        for i, entry in enumerate(self.emotion_buffer):
            emotion = entry['emotion']
            confidence = entry['confidence']
            # Give more weight to recent emotions
            recency_weight = (i + 1) / len(self.emotion_buffer)
            weighted_confidence = confidence * recency_weight
            
            if emotion not in emotion_votes:
                emotion_votes[emotion] = 0
            emotion_votes[emotion] += weighted_confidence
            total_weight += weighted_confidence

        if not emotion_votes:
            return
            
        # Find dominant emotion
        dominant_emotion = max(emotion_votes, key=emotion_votes.get)
        dominant_confidence = emotion_votes[dominant_emotion] / total_weight
        
        # Add to history for trend analysis
        self.emotion_history.append({
            'emotion': dominant_emotion,
            'confidence': dominant_confidence,
            'timestamp': time.time()
        })
        
        # Check for emotion stability
        if dominant_emotion == self.last_stable_emotion:
            self.emotion_stability_counter += 1
        else:
            self.emotion_stability_counter = 0
            
        # Only change emotion if it's stable enough or confidence is very high
        should_change = (
            self.emotion_stability_counter >= self.min_stability_frames or
            dominant_confidence > 0.85 or
            (self.current_emotion == "neutral" and dominant_confidence > 0.7)
        )
        
        if should_change:
            # Smooth transition using exponential moving average
            if self.current_emotion != dominant_emotion:
                self.current_emotion = dominant_emotion
                self.last_stable_emotion = dominant_emotion
                
            # Smooth confidence transition
            target_confidence = min(dominant_confidence, 0.95)
            self.emotion_confidence = (
                self.emotion_confidence * (1 - self.emotion_transition_speed) +
                target_confidence * self.emotion_transition_speed
            )

    def get_frame(self):
        """
        Capture and process a frame from the camera
        
        Returns:
            tuple: (success, frame, face_detected, emotion, confidence)
        """
        if not self.camera or not self.is_running:
            return False, None, False, "neutral", 0.0
        
        ret, frame = self.camera.read()
        if not ret:
            return False, None, False, "neutral", 0.0
        
        # Flip frame horizontally for mirror effect
        frame = cv2.flip(frame, 1)
        
        # Detect face
        face_detected, face_location = self.detect_face(frame)
        
        self.face_detected = face_detected
        self.face_location = face_location
        self.latest_frame = frame.copy()
        
        # Trigger emotion analysis regardless; DeepFace can detect internally
        self.analyze_emotion_async(frame)
        
        # Get current emotion (thread-safe)
        with self.analysis_lock:
            emotion = self.current_emotion
            confidence = self.emotion_confidence
        
        return True, frame, face_detected, emotion, confidence

    def draw_debug_info(self, frame):
        """
        Draw debug information on the frame
        
        Args:
            frame (numpy.ndarray): Frame to draw on
        
        Returns:
            numpy.ndarray: Frame with debug info
        """
        if self.face_detected and self.face_location is not None:
            x, y, w, h = self.face_location
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)

        # Draw emotion text
        text = f"{self.current_emotion.upper()} ({self.emotion_confidence:.2f})"
        cv2.putText(frame, text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 
                    1, (0, 255, 0), 2)

        return frame

    def get_current_emotion(self):
        """
        Get the current smoothed emotion
        
        Returns:
            tuple: (emotion, confidence)
        """
        with self.analysis_lock:
            return self.current_emotion, self.emotion_confidence

    def reset_emotion_buffer(self):
        """Clear the emotion smoothing buffer"""
        with self.analysis_lock:
            self.emotion_buffer.clear()
            if config.DEBUG_MODE:
                print("[VisionProcessor] Emotion buffer reset")


if __name__ == "__main__":
    # Test the vision processor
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
                # Draw debug info
                frame = processor.draw_debug_info(frame)
                
                # Display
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
