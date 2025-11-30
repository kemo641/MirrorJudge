"""
Test Emotion Response System
اختبار نظام ردود المشاعر
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from simple_mirror_gui import SimpleMirrorGUI
from responses import ResponseGenerator
import threading
import time

def test_emotion_responses():
    """Test emotion responses directly"""
    
    print("=" * 50)
    print("🎭 Testing Emotion Response System")
    print("=" * 50)
    
    # Create GUI and response generator
    gui = SimpleMirrorGUI()
    responses = ResponseGenerator()
    
    def simulate_emotions():
        """Simulate different emotions being detected"""
        emotions_to_test = [
            ('happy', 0.95),
            ('sad', 0.88),
            ('angry', 0.92),
            ('surprise', 0.85),
            ('fear', 0.87),
            ('neutral', 0.90)
        ]
        
        for emotion, confidence in emotions_to_test:
            # Wait between emotions
            time.sleep(6)
            
            print(f"\n[TEST] Simulating {emotion} emotion (confidence: {confidence:.0%})")
            
            # Get response for this emotion
            response_text = responses.get_response(emotion)
            print(f"[TEST] Generated response: {response_text}")
            
            # Show in GUI
            gui.root.after(0, lambda e=emotion, r=response_text, c=confidence: 
                          gui.show_response(f"🎭 {e.upper()} ({c:.0%})\n{r}"))
            
            # Update emotion display
            gui.root.after(0, lambda e=emotion, c=confidence: 
                          gui.emotion_label.config(
                              text=f"{e.title()} - {gui.emotion_arabic.get(e, e)}",
                              fg=gui.emotion_colors.get(e, '#FFFFFF')
                          ))
            
            gui.root.after(0, lambda c=confidence: 
                          gui.confidence_label.config(text=f"الثقة: {c*100:.0f}%"))
    
    # Instructions
    instructions = [
        "🎭 Emotion Response Test Started",
        "- Each emotion will be tested with a 6-second interval",
        "- Watch for responses in the bottom panel",
        "- Emotions tested: happy, sad, angry, surprise, fear, neutral",
        "- Close window to exit"
    ]
    
    for instruction in instructions:
        print(instruction)
    
    print("=" * 50)
    
    # Start emotion simulation
    test_thread = threading.Thread(target=simulate_emotions, daemon=True)
    test_thread.start()
    
    # Run GUI
    gui.run()

if __name__ == "__main__":
    test_emotion_responses()
