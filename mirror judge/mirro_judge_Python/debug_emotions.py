"""
Debug Emotion Processing
تتبع معالجة المشاعر
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from simple_main import SimpleMirrorController
import time
import threading

def debug_emotions():
    """Debug emotion processing step by step"""
    
    print("=" * 60)
    print("🔍 DEBUG: Emotion Processing System")
    print("=" * 60)
    
    # Create controller
    controller = SimpleMirrorController()
    
    # Test individual components
    print("\n1. Testing Response Generator...")
    response = controller.responses.get_response('happy')
    print(f"   Response: {response}")
    
    print("\n2. Testing GUI Response Display...")
    if controller.gui:
        controller.gui.show_response("🔍 DEBUG: Testing GUI response display")
        print("   GUI response test sent")
    
    print("\n3. Testing Process Emotion Function...")
    # Force some emotions
    test_emotions = [
        ('happy', 0.85),
        ('sad', 0.75),
        ('angry', 0.90)
    ]
    
    for emotion, confidence in test_emotions:
        print(f"\n   Testing {emotion} ({confidence:.0%}):")
        print(f"   - Calling process_emotion...")
        controller.process_emotion(emotion, confidence)
        print(f"   - Waiting 3 seconds...")
        time.sleep(3)
    
    print("\n4. Starting normal operation...")
    print("   - GUI will start normally")
    print("   - Watch for debug messages in console")
    print("   - Responses should appear automatically")
    
    # Start the system
    controller.start()

if __name__ == "__main__":
    debug_emotions()
