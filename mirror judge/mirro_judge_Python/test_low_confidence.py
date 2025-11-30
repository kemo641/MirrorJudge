"""
Test Low Confidence Emotion Detection
اختبار كشف المشاعر منخفضة الثقة
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from simple_mirror_gui import SimpleMirrorGUI
from responses import ResponseGenerator
import threading
import time

def test_low_confidence():
    """Test low confidence emotion responses"""
    
    print("=" * 50)
    print("🎭 Testing LOW Confidence Emotions")
    print("=" * 50)
    
    # Create GUI and response generator
    gui = SimpleMirrorGUI()
    responses = ResponseGenerator()
    
    def simulate_low_emotions():
        """Simulate low confidence emotions"""
        low_confidence_emotions = [
            ('sad', 0.25),      # Very low
            ('angry', 0.35),    # Low
            ('fear', 0.45),     # Medium-low
            ('happy', 0.30),    # Low
            ('surprise', 0.40), # Medium-low
            ('sad', 0.50),      # Medium
            ('angry', 0.60),    # Medium-high
            ('neutral', 0.70),  # High (but neutral)
        ]
        
        for emotion, confidence in low_confidence_emotions:
            # Wait between emotions
            time.sleep(3)
            
            print(f"\n[TEST] Testing {emotion} with LOW confidence: {confidence:.0%}")
            
            # Get response for this emotion
            response_text = responses.get_response(emotion)
            print(f"[TEST] Response: {response_text}")
            
            # Show in GUI with confidence indicator
            display_text = f"🎭 {emotion.upper()} ({confidence:.0%})\n{response_text}"
            gui.root.after(0, lambda t=display_text: gui.show_response(t))
            
            # Update emotion display
            gui.root.after(0, lambda e=emotion, c=confidence: 
                          gui.emotion_label.config(
                              text=f"{e.title()} - {gui.emotion_arabic.get(e, e)}",
                              fg=gui.emotion_colors.get(e, '#FFFFFF')
                          ))
            
            gui.root.after(0, lambda c=confidence: 
                          gui.confidence_label.config(text=f"الثقة: {c*100:.0f}%"))
    
    # Instructions
    print("🎯 Testing emotions with confidence levels:")
    print("- 25% to 70% confidence range")
    print("- Should trigger responses with new low thresholds")
    print("- Minimum threshold now: 20%")
    print("- Force response threshold: 30%")
    print("- Debounce time: 1 second")
    print("=" * 50)
    
    # Start emotion simulation
    test_thread = threading.Thread(target=simulate_low_emotions, daemon=True)
    test_thread.start()
    
    # Run GUI
    gui.run()

if __name__ == "__main__":
    test_low_confidence()
