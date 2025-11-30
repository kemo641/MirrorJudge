"""
Magic Mirror GUI - Enhanced Interface
واجهة المرآة السحرية المحسنة
"""

import tkinter as tk
from tkinter import ttk
import cv2
from PIL import Image, ImageTk, ImageDraw, ImageFilter, ImageEnhance
import numpy as np
import math
import time
from threading import Thread
import config
from vision_processor import VisionProcessor

class MagicMirrorGUI:
    def __init__(self):
        """Initialize the Magic Mirror GUI"""
        self.root = tk.Tk()
        self.root.title("Mirror Judge")
        self.root.configure(bg='black')
        self.root.attributes('-fullscreen', True)
        self.root.bind('<Escape>', self.exit_fullscreen)
        self.root.bind('<F11>', self.toggle_fullscreen)
        
        # Get screen dimensions
        self.screen_width = self.root.winfo_screenwidth()
        self.screen_height = self.root.winfo_screenheight()
        
        # Initialize vision processor
        self.vision_processor = VisionProcessor()
        self.is_running = False
        
        # Animation variables
        self.animation_frame = 0
        self.glow_intensity = 0
        self.glow_direction = 1
        self.particle_positions = []
        self.init_particles()
        
        # Emotion colors and effects
        self.emotion_colors = {
            'happy': '#FFD700',      # Gold
            'sad': '#4169E1',        # Royal Blue
            'angry': '#DC143C',      # Crimson
            'surprise': '#FF69B4',   # Hot Pink
            'fear': '#8A2BE2',       # Blue Violet
            'disgust': '#32CD32',    # Lime Green
            'neutral': '#C0C0C0'     # Silver
        }
        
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
        self.start_camera()
        
    def init_particles(self):
        """Initialize magical particles for background effect"""
        self.particle_positions = []
        for _ in range(50):
            particle = {
                'x': np.random.randint(0, self.screen_width),
                'y': np.random.randint(0, self.screen_height),
                'speed': np.random.uniform(0.5, 2.0),
                'size': np.random.randint(1, 3),
                'opacity': np.random.uniform(0.3, 0.8)
            }
            self.particle_positions.append(particle)
    
    def setup_ui(self):
        """Setup the magical mirror interface"""
        # Main container
        self.main_frame = tk.Frame(self.root, bg='black')
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        # Title area (Mirror Judge name at the top)
        self.title_frame = tk.Frame(self.main_frame, bg='black')
        self.title_frame.pack(fill=tk.X, pady=(20, 10))

        self.title_label = tk.Label(
            self.title_frame,
            text="Mirror Judge",
            font=('Georgia', 32, 'bold'),
            fg='#D4AF37',  # antique gold
            bg='black'
        )
        self.title_label.pack()

        # Mirror area in the middle
        self.video_frame = tk.Frame(self.main_frame, bg='black')
        self.video_frame.pack(expand=True)

        # Old-style mirror border
        self.mirror_border = tk.Frame(
            self.video_frame,
            bg='#3b2f2f',  # dark wood tone
            bd=8,
            relief='ridge'
        )

        # Set portrait shape for the mirror frame
        self.mirror_height = int(self.screen_height * 0.65)
        self.mirror_width = int(self.mirror_height * 0.6)
        self.mirror_border.config(width=self.mirror_width, height=self.mirror_height)
        self.mirror_border.pack(padx=40, pady=10)
        self.mirror_border.pack_propagate(False)

        # Video inside the mirror
        self.video_label = tk.Label(
            self.mirror_border,
            bg='black'
        )
        self.video_label.pack(expand=True)

        # Status and response panel at the bottom
        self.status_frame = tk.Frame(self.main_frame, bg='black', height=180)
        self.status_frame.pack(fill=tk.X, side=tk.BOTTOM)
        self.status_frame.pack_propagate(False)

        # Emotion display
        self.emotion_label = tk.Label(
            self.status_frame,
            text="محايد - Neutral",
            font=('Arial', 20, 'bold'),
            fg='#C0C0C0',
            bg='black'
        )
        self.emotion_label.pack(pady=(10, 0))

        # Confidence bar
        self.confidence_var = tk.DoubleVar()
        self.confidence_bar = ttk.Progressbar(
            self.status_frame,
            variable=self.confidence_var,
            maximum=100,
            length=300,
            style='Magical.Horizontal.TProgressbar'
        )
        self.confidence_bar.pack(pady=5)

        # Response text under the mirror
        self.response_label = tk.Label(
            self.status_frame,
            text="المرآة جاهزة لتحليل مشاعرك...",
            font=('Arial', 16),
            fg='#D4D4D4',
            bg='black',
            wraplength=self.screen_width - 200,
            justify=tk.CENTER
        )
        self.response_label.pack(pady=(10, 15))

        # Configure styles (used for confidence bar)
        self.setup_styles()
        
    def setup_styles(self):
        """Setup magical visual styles"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Magical progress bar style
        style.configure(
            'Magical.Horizontal.TProgressbar',
            background='#FFD700',
            troughcolor='#2F2F2F',
            borderwidth=0,
            lightcolor='#FFD700',
            darkcolor='#FFD700'
        )
        
    def create_magical_border(self, image, emotion='neutral'):
        """Create a magical glowing border around the image"""
        # Convert to PIL Image
        pil_image = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
        
        # Create a larger canvas for the border effect
        border_size = 20
        new_width = pil_image.width + border_size * 2
        new_height = pil_image.height + border_size * 2
        
        # Create magical background
        magical_bg = Image.new('RGBA', (new_width, new_height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(magical_bg)
        
        # Get emotion color
        color = self.emotion_colors.get(emotion, '#C0C0C0')
        
        # Create glowing effect
        for i in range(border_size):
            alpha = int(255 * (1 - i / border_size) * self.glow_intensity)
            glow_color = tuple(int(color[j:j+2], 16) for j in (1, 3, 5)) + (alpha,)
            
            draw.rectangle([
                i, i, new_width - i - 1, new_height - i - 1
            ], outline=glow_color, width=2)
        
        # Paste the original image
        magical_bg.paste(pil_image, (border_size, border_size))
        
        return magical_bg
    
    def add_magical_particles(self, image):
        """Add floating magical particles to the image"""
        draw = ImageDraw.Draw(image)
        
        for particle in self.particle_positions:
            # Update particle position
            particle['y'] -= particle['speed']
            if particle['y'] < 0:
                particle['y'] = image.height
                particle['x'] = np.random.randint(0, image.width)
            
            # Draw particle with glow effect
            x, y = int(particle['x']), int(particle['y'])
            size = particle['size']
            opacity = int(255 * particle['opacity'] * self.glow_intensity)
            
            # Create glowing particle
            for r in range(size, 0, -1):
                alpha = int(opacity * (size - r + 1) / size)
                color = (255, 255, 255, alpha)
                draw.ellipse([x-r, y-r, x+r, y+r], fill=color)
    
    def add_emotion_overlay(self, image, emotion, confidence):
        """Add emotion-specific magical overlay"""
        draw = ImageDraw.Draw(image)
        
        # Get emotion info
        emotion_text = self.emotion_arabic.get(emotion, emotion)
        color = self.emotion_colors.get(emotion, '#C0C0C0')
        
        # Add magical aura based on emotion
        if emotion != 'neutral' and confidence > 0.5:
            # Create pulsing aura
            pulse = math.sin(self.animation_frame * 0.1) * 0.3 + 0.7
            aura_alpha = int(255 * confidence * pulse * 0.3)
            
            # Draw aura around face area (if detected)
            center_x, center_y = image.width // 2, image.height // 2
            aura_radius = int(100 * confidence * pulse)
            
            for r in range(aura_radius, 0, -5):
                alpha = int(aura_alpha * (aura_radius - r) / aura_radius)
                aura_color = tuple(int(color[j:j+2], 16) for j in (1, 3, 5)) + (alpha,)
                draw.ellipse([
                    center_x - r, center_y - r,
                    center_x + r, center_y + r
                ], outline=aura_color, width=3)
    
    def process_frame(self, frame):
        """Process frame with magical effects"""
        # Create magical border
        magical_frame = self.create_magical_border(frame, self.current_emotion)
        
        # Add particles
        self.add_magical_particles(magical_frame)
        
        # Add emotion overlay
        self.add_emotion_overlay(magical_frame, self.current_emotion, self.current_confidence)
        
        return magical_frame
    
    def update_animation(self):
        """Update animation parameters"""
        self.animation_frame += 1
        
        # Update glow intensity
        self.glow_intensity += 0.02 * self.glow_direction
        if self.glow_intensity >= 1.0:
            self.glow_intensity = 1.0
            self.glow_direction = -1
        elif self.glow_intensity <= 0.3:
            self.glow_intensity = 0.3
            self.glow_direction = 1
    
    def update_frame(self):
        """Update video frame with magical effects"""
        if not self.is_running:
            return
            
        try:
            success, frame, face_detected, emotion, confidence = self.vision_processor.get_frame()
            
            if success and frame is not None:
                self.current_emotion = emotion
                self.current_confidence = confidence
                
                # Resize frame to a fixed medium size for the mirror
                max_width = 800
                max_height = 450
                h, w = frame.shape[:2]
                scale = min(max_width / w, max_height / h)
                new_w = int(w * scale)
                new_h = int(h * scale)
                frame_resized = cv2.resize(frame, (new_w, new_h))

                # Convert to PhotoImage without extra visual effects
                frame_rgb = cv2.cvtColor(frame_resized, cv2.COLOR_BGR2RGB)
                image = Image.fromarray(frame_rgb)
                photo = ImageTk.PhotoImage(image)

                # Update video label inside the mirror
                self.video_label.config(image=photo)
                self.video_label.image = photo

                # Update mirror border color slightly by emotion
                border_color = self.emotion_colors.get(emotion, '#3b2f2f')
                self.mirror_border.config(bg=border_color)

                # Update emotion display text
                emotion_text = f"{self.emotion_arabic.get(emotion, emotion)} - {emotion.title()}"
                self.emotion_label.config(
                    text=emotion_text,
                    fg=self.emotion_colors.get(emotion, '#C0C0C0')
                )

                # Update confidence
                self.confidence_var.set(confidence * 100)
            
        except Exception as e:
            if config.DEBUG_MODE:
                print(f"[MagicMirror] Frame update error: {e}")
        
        # Schedule next update
        self.root.after(33, self.update_frame)  # ~30 FPS
    
    def start_camera(self):
        """Start the camera and begin processing"""
        if self.vision_processor.start_camera():
            self.is_running = True
            self.current_emotion = "neutral"
            self.current_confidence = 0.0
            self.update_frame()
        else:
            self.emotion_label.config(text="خطأ في تشغيل الكاميرا", fg='red')
    
    def stop_camera(self):
        """Stop the camera"""
        self.is_running = False
        if self.vision_processor:
            self.vision_processor.stop_camera()

    def show_response(self, text):
        """Show response text under the mirror"""
        try:
            self.response_label.config(text=text)
        except Exception as e:
            if config.DEBUG_MODE:
                print(f"[MagicMirrorGUI] show_response error: {e}")

    def exit_fullscreen(self, event=None):
        """Exit fullscreen mode"""
        self.root.attributes('-fullscreen', False)
    
    def toggle_fullscreen(self, event=None):
        """Toggle fullscreen mode"""
        current = self.root.attributes('-fullscreen')
        self.root.attributes('-fullscreen', not current)

    def run(self):
        """Start the magical mirror application"""
        try:
            self.root.mainloop()
        finally:
            self.stop_camera()

if __name__ == "__main__":
    app = MagicMirrorGUI()
    app.run()
