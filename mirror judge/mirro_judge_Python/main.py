"""
MirrorJudge - Main Controller
A mystical smart mirror that analyzes emotions and speaks philosophical wisdom

This is the core system that orchestrates all modules:
- Vision processing (face detection & emotion recognition)
- Response generation (philosophical quotes)
- Voice output (text-to-speech)
- GUI (mystical mirror interface)
"""

import sys
import time
from PyQt5.QtCore import QTimer
from PyQt5.QtWidgets import QApplication

# Import our modules
import config
from vision_processor_clean import VisionProcessor
from responses import ResponseGenerator
from voice_output import VoiceOutput
from mirror_gui import MirrorGUI


class MirrorJudge:
    """
    Main controller for the MirrorJudge system.
    Coordinates all modules and manages the application flow.
    """
    
    def __init__(self):
        """Initialize the MirrorJudge system"""
        print("=" * 60)
        print("  MIRRORJUDGE - The Mystical Smart Mirror")
        print("=" * 60)
        print()
        
        # Initialize modules
        print("[MirrorJudge] Initializing modules...")
        
        self.vision = VisionProcessor()
        self.responses = ResponseGenerator()
        self.voice = VoiceOutput()
        
        # State tracking
        self.last_emotion = None
        self.last_emotion_time = 0
        self.intro_shown = False
        self.running = False
        
        # Frame counter for FPS
        self.frame_count = 0
        self.fps_start_time = time.time()
        self.current_fps = 0
        
        print("[MirrorJudge] All modules initialized successfully!")
        print()
    
    def start(self):
        """Start the MirrorJudge system"""
        print("[MirrorJudge] Starting system...")
        
        # Start camera
        if not self.vision.start_camera():
            print("[MirrorJudge] ERROR: Failed to start camera!")
            return False
        
        # Create GUI
        self.app = QApplication(sys.argv)
        self.gui = MirrorGUI()
        self.gui.show()
        
        # Setup update timer (runs at ~30 FPS)
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update)
        self.update_timer.start(33)  # ~30 FPS
        
        # Show intro message after a short delay
        QTimer.singleShot(1500, self.show_intro)
        
        self.running = True
        print("[MirrorJudge] System started! Press ESC or Q to quit.")
        print()
        
        # Run the application
        exit_code = self.app.exec_()
        
        # Cleanup
        self.shutdown()
        
        return exit_code
    
    def show_intro(self):
        """Show introductory message"""
        if not self.intro_shown:
            intro_message = self.responses.get_intro_message()
            self.gui.show_intro_message(intro_message)
            self.voice.speak(intro_message, "neutral")
            self.intro_shown = True
            
            if config.DEBUG_MODE:
                print(f"[MirrorJudge] Intro: {intro_message}")
    
    def update(self):
        """
        Main update loop - called every frame
        Captures video, detects emotion, and triggers responses
        """
        if not self.running:
            return
        
        # Get frame from camera
        success, frame, face_detected, emotion, confidence = self.vision.get_frame()
        
        if not success:
            print("[MirrorJudge] Warning: Failed to get frame")
            return
        
        # Optional debug overlay
        if config.DEBUG_MODE:
            frame = self.vision.draw_debug_info(frame)
        
        # Update GUI with frame
        self.gui.update_frame(frame)
        
        # Update FPS counter
        if config.SHOW_FPS:
            self._update_fps()
        
        # Process emotion when we have any confidence or first-time initialization
        if confidence > 0 or self.last_emotion is None:
            self.process_emotion(emotion, confidence)
        
        # Update GUI emotion indicator
        self.gui.update_emotion(emotion)
    
    def process_emotion(self, emotion, confidence):
        """
        Process detected emotion and trigger appropriate response
        
        Args:
            emotion (str): Detected emotion
            confidence (float): Detection confidence
        """
        current_time = time.time()
        
        # Check if emotion has changed significantly
        emotion_changed = (emotion != self.last_emotion)
        
        # Debounce: only react if enough time has passed since last reaction
        time_since_last = current_time - self.last_emotion_time
        can_react = time_since_last >= config.DEBOUNCE_TIME
        
        # Only trigger response if emotion changed AND debounce period passed
        if emotion_changed and can_react and not self.voice.is_busy():
            if config.DEBUG_MODE:
                print(f"[MirrorJudge] Emotion changed: {self.last_emotion} -> {emotion} (confidence: {confidence:.2f})")
            
            # Get appropriate response
            response_text = self.responses.get_response(emotion)
            
            # Show in GUI
            self.gui.show_quote(response_text, emotion)
            
            # Speak the response
            self.voice.speak(response_text, emotion)
            
            # Update state
            self.last_emotion = emotion
            self.last_emotion_time = current_time
            
            if config.DEBUG_MODE:
                print(f"[MirrorJudge] Response: {response_text}")
    
    def _update_fps(self):
        """Calculate and display FPS"""
        self.frame_count += 1
        elapsed = time.time() - self.fps_start_time
        
        if elapsed >= 1.0:
            self.current_fps = self.frame_count / elapsed
            self.frame_count = 0
            self.fps_start_time = time.time()
            
            if config.DEBUG_MODE:
                print(f"[MirrorJudge] FPS: {self.current_fps:.1f}")
    
    def shutdown(self):
        """Shutdown the system and cleanup resources"""
        print()
        print("[MirrorJudge] Shutting down...")
        
        self.running = False
        
        # Stop modules
        if hasattr(self, 'update_timer'):
            self.update_timer.stop()
        
        self.vision.stop_camera()
        self.voice.shutdown()
        
        print("[MirrorJudge] Shutdown complete. Goodbye!")
        print()


def main():
    """
    Main entry point for the MirrorJudge application
    """
    try:
        # Create and start the system
        mirror = MirrorJudge()
        exit_code = mirror.start()
        sys.exit(exit_code)
        
    except KeyboardInterrupt:
        print("\n[MirrorJudge] Interrupted by user")
        sys.exit(0)
        
    except Exception as e:
        print(f"\n[MirrorJudge] FATAL ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
