"""
Simple Mirror Main - Basic Version
الملف الرئيسي البسيط للمرآة
"""

import sys
import time
import threading
from simple_mirror_gui import SimpleMirrorGUI
from responses import ResponseGenerator
from voice_output import VoiceOutput
import config

class SimpleMirrorController:
    """
    المتحكم البسيط للمرآة الذكية
    Simple controller for the Smart Mirror system
    """
    
    def __init__(self):
        """Initialize the Simple Mirror system"""
        print("=" * 50)
        print("  المرآة الذكية - SMART MIRROR")
        print("=" * 50)
        print()
        
        # Initialize modules
        print("[SimpleMirror] تهيئة النظام...")
        
        self.responses = ResponseGenerator()
        
        # Initialize voice with error handling
        try:
            self.voice = VoiceOutput()
            self.voice_available = True
            print("[SimpleMirror] تم تهيئة الصوت بنجاح")
        except Exception as e:
            print(f"[SimpleMirror] تعذر تهيئة الصوت: {e}")
            self.voice = None
            self.voice_available = False
        
        self.gui = None
        
        # State tracking
        self.last_emotion = None
        self.last_emotion_time = 0
        self.intro_shown = False
        self.running = False
        
        print("[SimpleMirror] تم تهيئة النظام بنجاح!")
        print()
    
    def start(self):
        """Start the Simple Mirror system"""
        print("[SimpleMirror] بدء تشغيل المرآة الذكية...")
        
        try:
            # Create and start GUI
            self.gui = SimpleMirrorGUI()
            
            # Mark system as running before starting background threads
            self.running = True

            # Start emotion monitoring in separate thread
            self.emotion_thread = threading.Thread(target=self.emotion_monitor, daemon=True)
            self.emotion_thread.start()
            
            # Show intro after delay
            threading.Timer(3.0, self.show_intro).start()
            
            # Test response display after 8 seconds
            threading.Timer(8.0, self.test_response_display).start()
            
            # Force test emotion processing after 12 seconds
            threading.Timer(12.0, self.force_test_emotions).start()
            
            print("[SimpleMirror] المرآة الذكية جاهزة!")
            print("اضغط 'تشغيل الكاميرا' لبدء الكشف عن المشاعر")
            print()
            
            # Run the GUI
            self.gui.run()
            
        except Exception as e:
            print(f"[SimpleMirror] خطأ في التشغيل: {e}")
            return False
        finally:
            self.shutdown()
        
        return True
    
    def show_intro(self):
        """Show introduction"""
        if not self.intro_shown and self.gui:
            intro_message = "Welcome to Magic Mirror! I will analyze your emotions and provide wisdom."
            
            # Show in GUI
            print(f"[SimpleMirror] Showing intro in GUI: {intro_message}")
            self.gui.show_response(intro_message)
            
            # Speak introduction if voice is available
            if self.voice_available and self.voice:
                try:
                    self.voice.speak(intro_message, "neutral")
                    print(f"[SimpleMirror] Speaking intro: {intro_message}")
                except Exception as e:
                    print(f"[SimpleMirror] Voice error: {e}")
            else:
                # Print to console if no voice
                print(f"[SimpleMirror] Message: {intro_message}")
            
            self.intro_shown = True
            
            if config.DEBUG_MODE:
                print(f"[SimpleMirror] Intro shown: {intro_message}")
    
    def test_response_display(self):
        """Test response display functionality"""
        if self.gui:
            test_message = "🧪 Testing response display - This is a test message!"
            print(f"[SimpleMirror] Testing response display: {test_message}")
            self.gui.show_response(test_message)
            
            # Test another response after 15 seconds
            threading.Timer(15.0, lambda: self.gui.show_response("✨ Second test response - Magic Mirror is working!")).start()
    
    def force_test_emotions(self):
        """Force test emotion processing"""
        if self.gui:
            print("[SimpleMirror] FORCING emotion tests...")
            
            # Simulate detected emotions
            test_emotions = [
                ('sad', 0.85),
                ('angry', 0.92),
                ('happy', 0.78)
            ]
            
            def test_single_emotion(index=0):
                if index < len(test_emotions):
                    emotion, confidence = test_emotions[index]
                    print(f"[SimpleMirror] Force testing: {emotion} ({confidence:.2f})")
                    
                    # Use GUI thread for safe updates
                    if self.gui:
                        response_text = self.responses.get_response(emotion)
                        display_text = f"🎭 {emotion.upper()} ({confidence:.0%})\n{response_text}"
                        self.gui.root.after(0, lambda: self.gui.show_response(display_text))
                    
                    # Schedule next emotion test
                    if index + 1 < len(test_emotions):
                        self.gui.root.after(2000, lambda: test_single_emotion(index + 1))
            
            # Start the test sequence
            self.gui.root.after(0, lambda: test_single_emotion())
    
    def emotion_monitor(self):
        """Monitor emotions and provide responses"""
        while self.running:
            try:
                if self.gui and hasattr(self.gui, 'current_emotion'):
                    emotion = self.gui.current_emotion
                    confidence = self.gui.current_confidence
                    
                    # Debug: Show current emotion data
                    if config.DEBUG_MODE and emotion and confidence > 0:
                        print(f"[Monitor] Current: {emotion} ({confidence:.2f})")
                    
                    # Process emotion changes
                    self.process_emotion(emotion, confidence)
                
                time.sleep(0.5)  # Check every 500ms
                
            except Exception as e:
                if config.DEBUG_MODE:
                    print(f"[SimpleMirror] خطأ في مراقبة المشاعر: {e}")
                time.sleep(1)
    
    def process_emotion(self, emotion, confidence):
        """
        Process detected emotion and provide response
        
        Args:
            emotion (str): Detected emotion
            confidence (float): Detection confidence
        """
        if not emotion or confidence < 0.2:  # Very low threshold for maximum responses
            if config.DEBUG_MODE and emotion:
                print(f"[SimpleMirror] Emotion {emotion} ignored - low confidence: {confidence:.2f}")
            return
            
        current_time = time.time()
        
        # Check if emotion has changed significantly
        emotion_changed = (emotion != self.last_emotion) or (self.last_emotion is None)
        
        # Debounce: only react if enough time has passed
        time_since_last = current_time - self.last_emotion_time if self.last_emotion_time > 0 else 999
        can_react = time_since_last >= 1  # Minimal debounce (1 second)
        
        # Debug information
        if config.DEBUG_MODE:
            print(f"[SimpleMirror] Processing: {emotion} ({confidence:.2f}) | Last: {self.last_emotion} | Changed: {emotion_changed} | Can react: {can_react} | Time since last: {time_since_last:.1f}s")
        
        # Force response for ANY emotion above 0.2 (testing)
        if confidence > 0.2:
            print(f"[SimpleMirror] FORCE RESPONSE - Detected {emotion}: {confidence:.2f}")
            if self.gui:
                # Get actual philosophical response
                response_text = self.responses.get_response(emotion)
                display_text = f"🎭 {emotion.upper()} ({confidence:.0%})\n{response_text}"
                # Use GUI thread for safe updates
                def safe_show_response():
                    try:
                        self.gui.show_response(display_text)
                    except Exception as e:
                        print(f"[SimpleMirror] GUI update error: {e}")
                
                self.gui.root.after(0, safe_show_response)
                print(f"[SimpleMirror] FORCE response shown: {response_text[:50]}...")
        
        # Only trigger response if conditions are met
        if emotion_changed and can_react:
            # Check if voice is busy
            voice_busy = False
            if self.voice_available and self.voice:
                try:
                    voice_busy = self.voice.is_busy()
                except:
                    voice_busy = False
            
            if not voice_busy:
                if config.DEBUG_MODE:
                    print(f"[SimpleMirror] Emotion changed: {self.last_emotion} -> {emotion} ({confidence:.2f})")
                
                # Get appropriate response
                try:
                    response_text = self.responses.get_response(emotion)
                    print(f"[SimpleMirror] Generated response: {response_text}")
                    
                    # Show in GUI - ALWAYS show response (thread-safe)
                    if self.gui:
                        print(f"[SimpleMirror] Calling GUI show_response...")
                        
                        def safe_main_response():
                            try:
                                self.gui.show_response(response_text)
                            except Exception as e:
                                print(f"[SimpleMirror] Main GUI update error: {e}")
                        
                        self.gui.root.after(0, safe_main_response)
                        print(f"[SimpleMirror] GUI show_response called successfully")
                    else:
                        print("[SimpleMirror] ERROR: GUI not available!")
                    
                    # Speak the response if voice is available
                    if self.voice_available and self.voice:
                        try:
                            self.voice.speak(response_text, emotion)
                            print(f"[SimpleMirror] Speaking: {response_text}")
                        except Exception as e:
                            print(f"[SimpleMirror] Voice error: {e}")
                            print(f"[SimpleMirror] Text: {response_text}")
                    else:
                        # Print to console if no voice
                        print(f"[SimpleMirror] Response ({emotion}): {response_text}")
                    
                    # Update state
                    self.last_emotion = emotion
                    self.last_emotion_time = current_time
                    print(f"[SimpleMirror] State updated: last_emotion={emotion}")
                    
                except Exception as e:
                    print(f"[SimpleMirror] Error getting response: {e}")
                    import traceback
                    traceback.print_exc()
    
    def shutdown(self):
        """Shutdown the simple mirror system"""
        print()
        print("[SimpleMirror] إغلاق المرآة الذكية...")
        
        self.running = False
        
        # Stop voice output
        if self.voice_available and self.voice:
            try:
                self.voice.shutdown()
            except:
                pass
        
        print("[SimpleMirror] تم الإغلاق بنجاح. وداعاً!")
        print()

def main():
    """
    نقطة البداية الرئيسية للمرآة الذكية
    Main entry point for the Simple Mirror application
    """
    try:
        # Create and start the simple system
        simple_mirror = SimpleMirrorController()
        simple_mirror.start()
        
    except KeyboardInterrupt:
        print("\n[SimpleMirror] تم المقاطعة من قبل المستخدم")
        sys.exit(0)
        
    except Exception as e:
        print(f"\n[SimpleMirror] خطأ فادح: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
