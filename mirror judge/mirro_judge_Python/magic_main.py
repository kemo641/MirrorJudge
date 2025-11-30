"""
Magic Mirror Main - Enhanced Version
الملف الرئيسي للمرآة السحرية المحسنة
"""

import sys
import time
import threading
from magic_mirror_gui import MagicMirrorGUI
from responses import ResponseGenerator
from voice_output import VoiceOutput
import config

class MagicMirrorController:
    """
    المتحكم الرئيسي للمرآة السحرية
    Enhanced controller for the Magic Mirror system
    """
    
    def __init__(self):
        """Initialize the Magic Mirror system"""
        print("=" * 60)
        print("  🪞 المرآة السحرية - MAGIC MIRROR 🪞")
        print("=" * 60)
        print()
        
        # Initialize modules
        print("[MagicMirror] تهيئة النظام...")
        
        self.responses = ResponseGenerator()
        self.voice = VoiceOutput()
        self.gui = None
        
        # State tracking
        self.last_emotion = None
        self.last_emotion_time = 0
        self.intro_shown = False
        self.running = False
        
        print("[MagicMirror] تم تهيئة النظام بنجاح!")
        print()
    
    def start(self):
        """Start the Magic Mirror system"""
        print("[MagicMirror] بدء تشغيل المرآة السحرية...")
        
        try:
            # Create and start GUI
            self.gui = MagicMirrorGUI()
            
            # Mark system as running before starting background thread
            self.running = True

            # Start emotion monitoring in separate thread
            self.emotion_thread = threading.Thread(target=self.emotion_monitor, daemon=True)
            self.emotion_thread.start()
            
            # Show intro after delay
            threading.Timer(2.0, self.show_intro).start()
            
            print("[MagicMirror] المرآة السحرية جاهزة! اضغط ESC للخروج")
            print()
            
            # Run the GUI
            self.gui.run()
            
        except Exception as e:
            print(f"[MagicMirror] خطأ في التشغيل: {e}")
            return False
        finally:
            self.shutdown()
        
        return True
    
    def show_intro(self):
        """Show magical introduction"""
        if not self.intro_shown and self.gui:
            intro_message = "مرحباً بك في المرآة السحرية! سأقوم بتحليل مشاعرك وإعطائك حكمة مناسبة"
            
            # Update GUI
            if hasattr(self.gui, 'emotion_label'):
                self.gui.emotion_label.config(text="المرآة السحرية ترحب بك")
            
            # Speak introduction
            self.voice.speak(intro_message, "neutral")
            self.intro_shown = True
            
            if config.DEBUG_MODE:
                print(f"[MagicMirror] مقدمة: {intro_message}")
    
    def emotion_monitor(self):
        """Monitor emotions and provide responses"""
        while self.running:
            try:
                if self.gui and hasattr(self.gui, 'current_emotion'):
                    emotion = self.gui.current_emotion
                    confidence = self.gui.current_confidence
                    
                    # Process emotion changes
                    self.process_emotion(emotion, confidence)
                
                time.sleep(0.1)  # Check every 100ms
                
            except Exception as e:
                if config.DEBUG_MODE:
                    print(f"[MagicMirror] خطأ في مراقبة المشاعر: {e}")
                time.sleep(1)
    
    def process_emotion(self, emotion, confidence):
        """
        Process detected emotion and provide magical response
        
        Args:
            emotion (str): Detected emotion
            confidence (float): Detection confidence
        """
        if not emotion:
            return

        # Use lower threshold for happy/angry to make them easier to detect
        base_threshold = 0.3
        if emotion in ("happy", "angry"):
            threshold = 0.15
        else:
            threshold = base_threshold

        if confidence < threshold:
            return
            
        current_time = time.time()
        
        # Check if emotion has changed significantly
        emotion_changed = (emotion != self.last_emotion)
        
        # Debounce: only react if enough time has passed
        time_since_last = current_time - self.last_emotion_time
        can_react = time_since_last >= config.DEBOUNCE_TIME
        
        # Only trigger response if conditions are met
        if emotion_changed and can_react and not self.voice.is_busy():
            if config.DEBUG_MODE:
                print(f"[MagicMirror] تغيير المشاعر: {self.last_emotion} -> {emotion} ({confidence:.2f})")
            
            # Get appropriate response
            response_text = self.responses.get_response(emotion)
            
            # Show response text in GUI (thread-safe)
            if self.gui and hasattr(self.gui, 'root'):
                def safe_show():
                    try:
                        if hasattr(self.gui, 'show_response'):
                            self.gui.show_response(response_text)
                    except Exception as e:
                        if config.DEBUG_MODE:
                            print(f"[MagicMirror] GUI update error: {e}")
                try:
                    self.gui.root.after(0, safe_show)
                except Exception as e:
                    if config.DEBUG_MODE:
                        print(f"[MagicMirror] after() scheduling error: {e}")
            
            # Speak the response with magical effect
            self.voice.speak(response_text, emotion)
            
            # Update state
            self.last_emotion = emotion
            self.last_emotion_time = current_time
            
            if config.DEBUG_MODE:
                print(f"[MagicMirror] استجابة: {response_text}")
    
    def shutdown(self):
        """Shutdown the magical mirror system"""
        print()
        print("[MagicMirror] إغلاق المرآة السحرية...")
        
        self.running = False
        
        # Stop voice output
        if self.voice:
            self.voice.shutdown()
        
        print("[MagicMirror] تم الإغلاق بنجاح. وداعاً!")
        print()

def main():
    """
    نقطة البداية الرئيسية للمرآة السحرية
    Main entry point for the Magic Mirror application
    """
    try:
        # Create and start the magical system
        magic_mirror = MagicMirrorController()
        magic_mirror.start()
        
    except KeyboardInterrupt:
        print("\n[MagicMirror] تم المقاطعة من قبل المستخدم")
        sys.exit(0)
        
    except Exception as e:
        print(f"\n[MagicMirror] خطأ فادح: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
