"""
Simple Mirror GUI - Basic Interface
واجهة بسيطة للمرآة بدون تأثيرات
"""

import tkinter as tk
from tkinter import ttk
import cv2
from PIL import Image, ImageTk
import threading
import time
import config
from vision_processor import VisionProcessor

class SimpleMirrorGUI:
    def __init__(self):
        """Initialize the Simple Mirror GUI"""
        self.root = tk.Tk()
        self.root.title("Magic Mirror - Emotion Detection")
        self.root.configure(bg='#0a0a0a')
        self.root.attributes('-fullscreen', True)
        self.root.bind('<Escape>', self.exit_fullscreen)
        
        # Get screen dimensions
        self.screen_width = self.root.winfo_screenwidth()
        self.screen_height = self.root.winfo_screenheight()
        
        # Initialize vision processor
        self.vision_processor = VisionProcessor()
        self.is_running = False
        
        # Current emotion data
        self.current_emotion = "neutral"
        self.current_confidence = 0.0
        
        # Magical emotion colors
        self.emotion_colors = {
            'happy': '#FFD700',      # Gold
            'sad': '#4169E1',        # Royal Blue
            'angry': '#DC143C',      # Crimson
            'surprise': '#FF69B4',   # Hot Pink
            'fear': '#9370DB',       # Medium Purple
            'disgust': '#32CD32',    # Lime Green
            'neutral': '#C0C0C0'     # Silver
        }
        
        # Arabic emotion names
        self.emotion_arabic = {
            'happy': 'سعيد',
            'sad': 'حزين',
            'angry': 'غاضب',
            'surprise': 'متفاجئ',
            'fear': 'خائف',
            'disgust': 'منزعج',
            'neutral': 'محايد'
        }
        
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the magical mirror interface"""
        # Main container
        main_frame = tk.Frame(self.root, bg='#0a0a0a')
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title with magical styling
        title_label = tk.Label(
            main_frame,
            text="🪞 Magic Mirror 🪞",
            font=('Arial', 24, 'bold'),
            fg='#FFD700',
            bg='#0a0a0a'
        )
        title_label.pack(pady=10)
        
        # Video frame with fixed size to prevent pushing responses down
        video_container = tk.Frame(main_frame, bg='#0a0a0a', height=380)
        video_container.pack(fill=tk.X, padx=30, pady=10)
        video_container.pack_propagate(False)  # Prevent resizing
        
        # Create magical border frame
        self.border_frame = tk.Frame(
            video_container, 
            bg='#C0C0C0',
            relief='raised',
            bd=3
        )
        self.border_frame.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)
        
        # Video label inside border
        self.video_label = tk.Label(self.border_frame, bg='#0a0a0a')
        self.video_label.pack(expand=True, fill=tk.BOTH, padx=5, pady=5)
        
        # Bottom panel for information - balanced size
        bottom_panel = tk.Frame(main_frame, bg='#0a0a0a', height=250)
        bottom_panel.pack(fill=tk.X, side=tk.BOTTOM)
        bottom_panel.pack_propagate(False)
        
        # Emotion display with magical styling
        self.emotion_label = tk.Label(
            bottom_panel,
            text="محايد - Neutral",
            font=('Arial', 24, 'bold'),
            fg='#C0C0C0',
            bg='#0a0a0a'
        )
        self.emotion_label.pack(pady=10)
        
        # Confidence display
        self.confidence_label = tk.Label(
            bottom_panel,
            text="الثقة: 0%",
            font=('Arial', 16),
            fg='#888888',
            bg='#0a0a0a'
        )
        self.confidence_label.pack(pady=5)
        
        # Response section title
        response_title = tk.Label(
            bottom_panel,
            text="📜 Wisdom & Responses 📜",
            font=('Arial', 16, 'bold'),
            fg='#888888',
            bg='#0a0a0a'
        )
        response_title.pack(pady=(10, 5))
        
        # Large response display area with visible background
        response_frame = tk.Frame(bottom_panel, bg='#1a1a1a', relief='raised', bd=3)
        response_frame.pack(pady=10, fill=tk.X, padx=30)
        
        self.response_label = tk.Label(
            response_frame,
            text="🪞 Welcome to Magic Mirror! I will analyze your emotions and provide wisdom. 🪞",
            font=('Arial', 16, 'bold'),
            fg='#FFD700',
            bg='#1a1a1a',
            wraplength=self.screen_width-200,
            justify=tk.CENTER,
            height=4,
            relief='flat',
            bd=0
        )
        self.response_label.pack(pady=10, fill=tk.X, padx=15)
        
        # Hidden control buttons (show on mouse move)
        self.control_frame = tk.Frame(main_frame, bg='#0a0a0a')
        self.control_frame.place(x=10, y=10)
        
        # Start button
        self.start_btn = tk.Button(
            self.control_frame,
            text="▶ تشغيل",
            command=self.start_camera,
            bg='#2d5a2d',
            fg='white',
            font=('Arial', 10, 'bold'),
            relief='flat',
            padx=15
        )
        self.start_btn.pack(side=tk.LEFT, padx=5)
        
        # Stop button
        self.stop_btn = tk.Button(
            self.control_frame,
            text="⏹ إيقاف",
            command=self.stop_camera,
            bg='#5a2d2d',
            fg='white',
            font=('Arial', 10, 'bold'),
            relief='flat',
            padx=15
        )
        self.stop_btn.pack(side=tk.LEFT, padx=5)
        
        # Test button
        self.test_btn = tk.Button(
            self.control_frame,
            text="🧪 Test",
            command=self.test_response,
            bg='#5a5a2d',
            fg='white',
            font=('Arial', 10, 'bold'),
            relief='flat',
            padx=15
        )
        self.test_btn.pack(side=tk.LEFT, padx=5)
        
        # Auto-start camera
        self.root.after(1000, self.start_camera)
        
        # Test response display immediately
        self.root.after(2000, lambda: self.show_response("🧪 Testing response display - Magic Mirror is working!"))
        
        # Bind events
        self.root.protocol("WM_DELETE_WINDOW", self.exit_app)
        self.root.bind('<Motion>', self.show_controls)
        self.root.bind('<Button-1>', self.hide_controls)
    
    def show_controls(self, event=None):
        """Show control buttons"""
        self.control_frame.place(x=10, y=10)
    
    def hide_controls(self, event=None):
        """Hide control buttons after delay"""
        self.root.after(3000, lambda: self.control_frame.place_forget())
    
    def exit_fullscreen(self, event=None):
        """Exit fullscreen mode"""
        self.exit_app()
    
    def test_response(self):
        """Test response display"""
        import random
        test_messages = [
            "🧪 This is a test response!",
            "✨ Magic Mirror is working perfectly!",
            "🎭 Testing emotion response system",
            "🪞 Response display test successful!",
            "🌟 All systems operational!"
        ]
        message = random.choice(test_messages)
        print(f"[GUI] Testing response: {message}")
        self.show_response(message)
        
    def start_camera(self):
        """Start the camera"""
        if self.vision_processor.start_camera():
            self.is_running = True
            self.update_frame()
            self.emotion_label.config(text="الكاميرا تعمل...", fg='green')
        else:
            self.emotion_label.config(text="خطأ في تشغيل الكاميرا", fg='red')
    
    def stop_camera(self):
        """Stop the camera"""
        self.is_running = False
        if self.vision_processor:
            self.vision_processor.stop_camera()
        self.video_label.config(image='')
        self.emotion_label.config(text="الكاميرا متوقفة", fg='red')
        
    def update_frame(self):
        """Update video frame with magical effects"""
        if not self.is_running:
            return
            
        try:
            success, frame, face_detected, emotion, confidence = self.vision_processor.get_frame()
            
            if success and frame is not None:
                # Update emotion data with low threshold for maximum responsiveness
                if confidence > 0.2:
                    self.current_emotion = emotion
                    self.current_confidence = confidence
                
                # Calculate frame size for display - fixed maximum size
                max_display_width = 550  # Fixed maximum width
                max_display_height = 320  # Fixed maximum height
                
                frame_height, frame_width = frame.shape[:2]
                scale = min(max_display_width/frame_width, max_display_height/frame_height)
                new_width = int(frame_width * scale)
                new_height = int(frame_height * scale)
                
                frame_resized = cv2.resize(frame, (new_width, new_height))
                
                # Draw magical face detection
                if face_detected and hasattr(self.vision_processor, 'face_location') and self.vision_processor.face_location is not None:
                    x, y, w, h = self.vision_processor.face_location
                    # Scale coordinates
                    x = int(x * scale)
                    y = int(y * scale)
                    w = int(w * scale)
                    h = int(h * scale)
                    
                    # Get emotion color
                    color = self.emotion_colors.get(self.current_emotion, '#C0C0C0')
                    color_bgr = tuple(int(color[i:i+2], 16) for i in (5, 3, 1))
                    
                    # Draw magical border around face
                    thickness = 3
                    cv2.rectangle(frame_resized, (x-5, y-5), (x+w+5, y+h+5), color_bgr, thickness)
                    cv2.rectangle(frame_resized, (x-10, y-10), (x+w+10, y+h+10), color_bgr, 1)
                    
                    # Add emotion text with background
                    emotion_text = f"{self.current_emotion.upper()} ({self.current_confidence:.1f})"
                    text_size = cv2.getTextSize(emotion_text, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)[0]
                    cv2.rectangle(frame_resized, (x, y-35), (x+text_size[0]+10, y-5), (0, 0, 0), -1)
                    cv2.putText(frame_resized, emotion_text, (x+5, y-15), 
                              cv2.FONT_HERSHEY_SIMPLEX, 0.7, color_bgr, 2)
                
                # Convert to PhotoImage
                frame_rgb = cv2.cvtColor(frame_resized, cv2.COLOR_BGR2RGB)
                image = Image.fromarray(frame_rgb)
                photo = ImageTk.PhotoImage(image)
                
                # Update video label
                self.video_label.config(image=photo)
                self.video_label.image = photo
                
                # Update magical border color
                border_color = self.emotion_colors.get(self.current_emotion, '#C0C0C0')
                self.border_frame.config(bg=border_color)
                
                # Update emotion display
                emotion_ar = self.emotion_arabic.get(self.current_emotion, self.current_emotion)
                emotion_text = f"{emotion_ar} - {self.current_emotion.title()}"
                emotion_color = self.emotion_colors.get(self.current_emotion, '#C0C0C0')
                
                self.emotion_label.config(text=emotion_text, fg=emotion_color)
                self.confidence_label.config(text=f"الثقة: {self.current_confidence*100:.0f}%")
                
        except Exception as e:
            if config.DEBUG_MODE:
                print(f"[SimpleMirror] Frame update error: {e}")
        
        # Schedule next update
        if self.is_running:
            self.root.after(33, self.update_frame)  # ~30 FPS
    
    def show_response(self, text):
        """Show response text with magical effect"""
        print(f"[GUI] Showing response: {text}")  # Debug
        
        # Show the response with bright colors and animation
        self.response_label.config(
            text=f"✨ {text} ✨",
            fg='#FFD700',
            font=('Arial', 20, 'bold'),
            bg='#2a2a2a',  # Brighter background
            relief='raised'
        )
        
        # Make the frame glow
        response_frame = self.response_label.master
        response_frame.config(bg='#FFD700', bd=5)
        
        # Force update the display (safe method)
        try:
            self.response_label.update()
        except:
            pass  # Ignore update errors
        
        # Animate the glow effect
        def animate_glow():
            # Pulse effect
            response_frame.config(bg='#FFA500')  # Orange glow
            self.root.after(500, lambda: response_frame.config(bg='#FFD700'))  # Gold glow
        
        # Start animation
        animate_glow()
        
        # Create a fade effect after 12 seconds
        def fade_response():
            self.response_label.config(
                fg='#888888',
                bg='#1a1a1a'
            )
            response_frame.config(bg='#1a1a1a', bd=3)
            
            # Clear completely after another 5 seconds
            self.root.after(5000, lambda: self.response_label.config(
                text="🪞 Magic Mirror is ready for your emotions... 🪞",
                fg='#666666'
            ))
        
        # Clear after 12 seconds with fade
        self.root.after(12000, fade_response)
    
    def exit_app(self):
        """Exit the application"""
        self.is_running = False
        if self.vision_processor:
            self.vision_processor.stop_camera()
        self.root.quit()
        self.root.destroy()
    
    def run(self):
        """Start the application"""
        self.root.mainloop()

if __name__ == "__main__":
    app = SimpleMirrorGUI()
    app.run()
