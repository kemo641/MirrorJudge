"""
Test Magic Mirror Layout
اختبار تخطيط المرآة السحرية
"""

import tkinter as tk
import threading
import time

def test_layout():
    """Test the layout with fixed video size"""
    
    root = tk.Tk()
    root.title("Magic Mirror - Layout Test")
    root.configure(bg='#0a0a0a')
    root.attributes('-fullscreen', True)
    root.bind('<Escape>', lambda e: root.quit())
    
    # Get screen dimensions
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    
    # Main container
    main_frame = tk.Frame(root, bg='#0a0a0a')
    main_frame.pack(fill=tk.BOTH, expand=True)
    
    # Title
    title_label = tk.Label(
        main_frame,
        text="🪞 Magic Mirror Layout Test 🪞",
        font=('Arial', 24, 'bold'),
        fg='#FFD700',
        bg='#0a0a0a'
    )
    title_label.pack(pady=10)
    
    # Video frame with fixed size
    video_container = tk.Frame(main_frame, bg='#0a0a0a', height=380)
    video_container.pack(fill=tk.X, padx=30, pady=10)
    video_container.pack_propagate(False)
    
    # Video placeholder
    video_placeholder = tk.Label(
        video_container,
        text="📹 Video Area (380px height)\n550x320 max size\nFixed size prevents pushing responses down",
        font=('Arial', 16),
        fg='#888888',
        bg='#1a1a1a',
        relief='raised',
        bd=3
    )
    video_placeholder.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)
    
    # Bottom panel
    bottom_panel = tk.Frame(main_frame, bg='#0a0a0a', height=250)
    bottom_panel.pack(fill=tk.X, side=tk.BOTTOM)
    bottom_panel.pack_propagate(False)
    
    # Emotion display
    emotion_label = tk.Label(
        bottom_panel,
        text="😊 Happy - سعيد",
        font=('Arial', 20, 'bold'),
        fg='#FFD700',
        bg='#0a0a0a'
    )
    emotion_label.pack(pady=5)
    
    # Confidence display
    confidence_label = tk.Label(
        bottom_panel,
        text="Confidence: 85%",
        font=('Arial', 14),
        fg='#888888',
        bg='#0a0a0a'
    )
    confidence_label.pack(pady=2)
    
    # Response section title
    response_title = tk.Label(
        bottom_panel,
        text="📜 Wisdom & Responses 📜",
        font=('Arial', 14, 'bold'),
        fg='#888888',
        bg='#0a0a0a'
    )
    response_title.pack(pady=(5, 2))
    
    # Response display area
    response_frame = tk.Frame(bottom_panel, bg='#1a1a1a', relief='raised', bd=3)
    response_frame.pack(pady=5, fill=tk.X, padx=30)
    
    response_label = tk.Label(
        response_frame,
        text="✨ This is where responses will appear! The video area above has a fixed size so responses stay visible. ✨",
        font=('Arial', 16, 'bold'),
        fg='#FFD700',
        bg='#1a1a1a',
        wraplength=screen_width-200,
        justify=tk.CENTER,
        height=4
    )
    response_label.pack(pady=10, fill=tk.X, padx=15)
    
    # Test responses
    def test_responses():
        responses = [
            "🧪 Testing layout - responses stay visible!",
            "✨ Video area is fixed, responses won't be pushed down!",
            "🎭 Perfect balance between video and text!",
            "🪞 Layout test successful!",
            "السعادة ليست وجهاً نرتديه، بل لحظة نختار أن نعيشها"
        ]
        
        for i, resp in enumerate(responses):
            time.sleep(4)
            root.after(0, lambda r=resp: response_label.config(
                text=f"✨ {r} ✨",
                fg='#FFD700',
                bg='#2a2a2a'
            ))
            root.after(0, lambda: response_frame.config(bg='#FFD700', bd=5))
            root.after(500, lambda: response_frame.config(bg='#1a1a1a', bd=3))
    
    # Instructions
    instructions = tk.Label(
        main_frame,
        text="Press ESC to exit • Responses will cycle every 4 seconds",
        font=('Arial', 12),
        fg='#666666',
        bg='#0a0a0a'
    )
    instructions.place(x=10, y=10)
    
    # Start test
    test_thread = threading.Thread(target=test_responses, daemon=True)
    test_thread.start()
    
    print("=" * 50)
    print("🪞 Magic Mirror Layout Test")
    print("- Video area: Fixed 380px height")
    print("- Response area: Fixed 250px height")
    print("- Video max size: 550x320")
    print("- Press ESC to exit")
    print("=" * 50)
    
    root.mainloop()

if __name__ == "__main__":
    test_layout()
