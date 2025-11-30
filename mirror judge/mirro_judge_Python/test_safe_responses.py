"""
Safe Response Testing - No Threading Issues
اختبار آمن للردود بدون مشاكل الخيوط
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from simple_mirror_gui import SimpleMirrorGUI
from responses import ResponseGenerator
import tkinter as tk

def test_safe_responses():
    """Test responses safely without threading issues"""
    
    print("=" * 50)
    print("🔒 Safe Response Testing")
    print("=" * 50)
    
    # Create GUI and response generator
    gui = SimpleMirrorGUI()
    responses = ResponseGenerator()
    
    # Test emotions to cycle through
    test_emotions = [
        ('happy', 0.95, '😊'),
        ('sad', 0.88, '😢'),
        ('angry', 0.92, '😠'),
        ('surprise', 0.85, '😲'),
        ('fear', 0.87, '😨'),
        ('neutral', 0.90, '😐')
    ]
    
    current_index = 0
    
    def show_next_emotion():
        """Show next emotion response"""
        nonlocal current_index
        
        if current_index < len(test_emotions):
            emotion, confidence, emoji = test_emotions[current_index]
            
            print(f"[TEST] Showing {emotion} ({confidence:.0%}) {emoji}")
            
            # Get response
            response_text = responses.get_response(emotion)
            display_text = f"{emoji} {emotion.upper()} ({confidence:.0%})\n{response_text}"
            
            # Update GUI safely
            gui.show_response(display_text)
            
            # Update emotion display
            gui.emotion_label.config(
                text=f"{emotion.title()} - {gui.emotion_arabic.get(emotion, emotion)}",
                fg=gui.emotion_colors.get(emotion, '#FFFFFF')
            )
            
            gui.confidence_label.config(text=f"الثقة: {confidence*100:.0f}%")
            
            current_index += 1
            
            # Schedule next emotion (every 5 seconds)
            if current_index < len(test_emotions):
                gui.root.after(5000, show_next_emotion)
            else:
                # Reset and start over
                current_index = 0
                gui.root.after(5000, show_next_emotion)
    
    # Add manual test button
    def manual_test():
        """Manual test button"""
        show_next_emotion()
    
    # Create test button
    test_button = tk.Button(
        gui.control_frame,
        text="🧪 Test Response",
        command=manual_test,
        bg='#4CAF50',
        fg='white',
        font=('Arial', 10, 'bold'),
        relief='raised',
        bd=2
    )
    test_button.pack(side=tk.LEFT, padx=5)
    
    # Instructions
    instructions = [
        "🔒 Safe Response Test Started",
        "- Emotions will cycle every 5 seconds",
        "- Click 'Test Response' for manual testing",
        "- No threading issues - all GUI thread safe",
        "- Close window to exit"
    ]
    
    for instruction in instructions:
        print(instruction)
    
    print("=" * 50)
    
    # Start first emotion after 3 seconds
    gui.root.after(3000, show_next_emotion)
    
    # Run GUI
    gui.run()

if __name__ == "__main__":
    test_safe_responses()
