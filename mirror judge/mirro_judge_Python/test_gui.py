"""
Test GUI Response Display
اختبار عرض الردود في الواجهة
"""

import tkinter as tk
import threading
import time

def test_gui_responses():
    """Test GUI response display directly"""
    
    # Create simple test window
    root = tk.Tk()
    root.title("Magic Mirror - Response Test")
    root.configure(bg='#0a0a0a')
    root.geometry("800x600")
    
    # Title
    title_label = tk.Label(
        root,
        text="🪞 Magic Mirror Response Test 🪞",
        font=('Arial', 24, 'bold'),
        fg='#FFD700',
        bg='#0a0a0a'
    )
    title_label.pack(pady=20)
    
    # Response display area
    response_label = tk.Label(
        root,
        text="Click the button to test responses...",
        font=('Arial', 20, 'bold'),
        fg='#FFD700',
        bg='#0a0a0a',
        wraplength=700,
        justify=tk.CENTER,
        height=4,
        relief='flat',
        bd=2
    )
    response_label.pack(pady=50, fill=tk.X, padx=50)
    
    def show_test_response():
        """Show a test response"""
        test_messages = [
            "🧪 This is a test response!",
            "✨ Magic Mirror is working perfectly!",
            "🎭 Testing emotion response system",
            "🪞 Response display test successful!",
            "🌟 All systems operational!",
            "السعادة ليست وجهاً نرتديه، بل لحظة نختار أن نعيشها",
            "الحزن ليس النهاية، بل نافذة لفهم عمق روحك",
            "Happiness is not a face we wear, but a moment we choose to live."
        ]
        
        import random
        message = random.choice(test_messages)
        print(f"[TEST] Showing response: {message}")
        
        # Show the response
        response_label.config(
            text=message,
            fg='#FFD700',
            font=('Arial', 22, 'bold'),
            bg='#1a1a1a',
            relief='raised',
            bd=3
        )
        
        # Force update
        response_label.update()
        root.update_idletasks()
        
        # Clear after 8 seconds
        def clear_response():
            response_label.config(
                text="Response cleared. Click button for another test.",
                fg='#888888',
                bg='#0a0a0a',
                relief='flat'
            )
        
        root.after(8000, clear_response)
    
    def auto_test():
        """Automatically test responses every 10 seconds"""
        show_test_response()
        root.after(10000, auto_test)
    
    # Test button
    test_btn = tk.Button(
        root,
        text="🧪 Test Response Display",
        command=show_test_response,
        bg='#5a5a2d',
        fg='white',
        font=('Arial', 16, 'bold'),
        padx=20,
        pady=10
    )
    test_btn.pack(pady=20)
    
    # Auto test button
    auto_btn = tk.Button(
        root,
        text="🔄 Start Auto Test",
        command=auto_test,
        bg='#2d5a2d',
        fg='white',
        font=('Arial', 16, 'bold'),
        padx=20,
        pady=10
    )
    auto_btn.pack(pady=10)
    
    # Exit button
    exit_btn = tk.Button(
        root,
        text="❌ Exit",
        command=root.quit,
        bg='#5a2d2d',
        fg='white',
        font=('Arial', 16, 'bold'),
        padx=20,
        pady=10
    )
    exit_btn.pack(pady=10)
    
    print("=" * 50)
    print("🪞 Magic Mirror GUI Test Started")
    print("Click 'Test Response Display' to test responses")
    print("Click 'Start Auto Test' for automatic testing")
    print("=" * 50)
    
    # Start the GUI
    root.mainloop()

if __name__ == "__main__":
    test_gui_responses()
