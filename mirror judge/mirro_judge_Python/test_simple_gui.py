"""
Test Simple Magic Mirror GUI
اختبار واجهة المرآة السحرية البسيطة
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from simple_mirror_gui import SimpleMirrorGUI
import threading
import time

def test_simple_gui():
    """Test the simple GUI with response display"""
    
    print("=" * 50)
    print("🪞 Testing Simple Magic Mirror GUI")
    print("=" * 50)
    
    # Create GUI
    gui = SimpleMirrorGUI()
    
    def test_responses():
        """Test responses every 5 seconds"""
        responses = [
            "🧪 First test response!",
            "✨ Second test - Magic Mirror working!",
            "🎭 Third test - Emotion system active!",
            "🪞 Fourth test - All systems go!",
            "🌟 Fifth test - Perfect operation!",
            "السعادة ليست وجهاً نرتديه، بل لحظة نختار أن نعيشها",
            "الحزن ليس النهاية، بل نافذة لفهم عمق روحك"
        ]
        
        for i, response in enumerate(responses):
            # Wait before showing each response
            time.sleep(5)
            print(f"[TEST] Showing response {i+1}: {response}")
            
            # Show response in GUI thread
            gui.root.after(0, lambda r=response: gui.show_response(r))
    
    # Start test thread
    test_thread = threading.Thread(target=test_responses, daemon=True)
    test_thread.start()
    
    print("GUI started. Responses will appear every 5 seconds.")
    print("Close the window to exit.")
    
    # Run GUI
    gui.run()

if __name__ == "__main__":
    test_simple_gui()
