"""
GUI Module for MirrorJudge
Creates a mystical mirror interface with magical aesthetics
"""

import sys
import cv2
import numpy as np
from PyQt5.QtWidgets import QApplication, QMainWindow, QLabel, QWidget, QVBoxLayout
from PyQt5.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, pyqtProperty
from PyQt5.QtGui import QImage, QPixmap, QPainter, QColor, QPen, QFont, QLinearGradient, QRadialGradient
from PyQt5.QtCore import QRect, QPoint
import config


class MirrorFrame(QWidget):
    """
    Custom widget that draws the mystical mirror frame with glow effects
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.glow_color = QColor(config.EMOTION_COLORS['neutral'])
        self.glow_intensity = 0.5
        self._opacity = 1.0
        
    def set_glow_color(self, emotion):
        """
        Set the glow color based on emotion
        
        Args:
            emotion (str): Current emotion
        """
        color_hex = config.EMOTION_COLORS.get(emotion.lower(), config.EMOTION_COLORS['neutral'])
        self.glow_color = QColor(color_hex)
        self.update()
    
    def set_glow_intensity(self, intensity):
        """
        Set glow intensity (0.0 to 1.0)
        
        Args:
            intensity (float): Glow intensity
        """
        self.glow_intensity = max(0.0, min(1.0, intensity))
        self.update()
    
    def paintEvent(self, event):
        """Draw the mirror frame with glow effect"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Get dimensions
        width = self.width()
        height = self.height()
        frame_width = 40
        
        # Draw outer glow (multiple layers for depth)
        for i in range(5, 0, -1):
            glow_width = frame_width + (i * 10)
            alpha = int(50 * self.glow_intensity * (i / 5.0))
            
            glow_color = QColor(self.glow_color)
            glow_color.setAlpha(alpha)
            
            pen = QPen(glow_color, glow_width)
            pen.setJoinStyle(Qt.RoundJoin)
            painter.setPen(pen)
            
            margin = glow_width // 2
            painter.drawRect(margin, margin, width - glow_width, height - glow_width)
        
        # Draw main frame with gradient
        gradient = QLinearGradient(0, 0, 0, height)
        frame_color = QColor(config.MIRROR_FRAME_COLOR)
        
        gradient.setColorAt(0, frame_color.lighter(120))
        gradient.setColorAt(0.5, frame_color)
        gradient.setColorAt(1, frame_color.darker(120))
        
        pen = QPen(gradient, frame_width)
        pen.setJoinStyle(Qt.RoundJoin)
        painter.setPen(pen)
        
        margin = frame_width // 2
        painter.drawRect(margin, margin, width - frame_width, height - frame_width)
        
        # Draw inner shadow
        shadow_color = QColor(0, 0, 0, 80)
        pen = QPen(shadow_color, 5)
        painter.setPen(pen)
        
        inner_margin = frame_width + 5
        painter.drawRect(inner_margin, inner_margin, 
                        width - (inner_margin * 2), height - (inner_margin * 2))


class QuoteLabel(QLabel):
    """
    Custom label for displaying quotes with fade animations
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._opacity = 0.0
        self.setAlignment(Qt.AlignCenter)
        self.setWordWrap(True)
        self.setStyleSheet(f"""
            QLabel {{
                color: {config.QUOTE_COLOR};
                background-color: transparent;
                padding: 20px;
                font-family: '{config.QUOTE_FONT_FAMILY}';
                font-size: {config.QUOTE_FONT_SIZE}px;
                font-style: italic;
            }}
        """)
    
    @pyqtProperty(float)
    def opacity(self):
        return self._opacity
    
    @opacity.setter
    def opacity(self, value):
        self._opacity = value
        self.update()
    
    def paintEvent(self, event):
        """Custom paint with opacity"""
        painter = QPainter(self)
        painter.setOpacity(self._opacity)
        super().paintEvent(event)


class MirrorGUI(QMainWindow):
    """
    Main GUI window for the MirrorJudge application.
    Displays webcam feed with mystical mirror frame and philosophical quotes.
    """
    
    def __init__(self):
        super().__init__()
        self.current_emotion = "neutral"
        self.quote_visible = False
        # Initialize attributes to avoid early resizeEvent access before they're created
        self.mirror_frame = None
        self.quote_label = None
        self.init_ui()
        
        if config.DEBUG_MODE:
            print("[MirrorGUI] Initialized")
    
    def init_ui(self):
        """Initialize the user interface"""
        # Window settings
        self.setWindowTitle(config.WINDOW_TITLE)
        self.setStyleSheet("background-color: black;")
        
        if config.FULLSCREEN:
            self.showFullScreen()
        else:
            self.setGeometry(100, 100, 1280, 720)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Layout
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Video display label
        self.video_label = QLabel()
        self.video_label.setAlignment(Qt.AlignCenter)
        self.video_label.setStyleSheet("background-color: black;")
        layout.addWidget(self.video_label)
        
        # Mirror frame overlay
        self.mirror_frame = MirrorFrame(self)
        self.mirror_frame.setGeometry(0, 0, self.width(), self.height())
        self.mirror_frame.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.mirror_frame.raise_()
        
        # Quote label (overlay)
        self.quote_label = QuoteLabel(self)
        self.quote_label.setGeometry(100, self.height() - 200, self.width() - 200, 150)
        self.quote_label.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.quote_label.raise_()
        
        # Fade animation for quotes
        self.fade_animation = QPropertyAnimation(self.quote_label, b"opacity")
        self.fade_animation.setDuration(int(config.QUOTE_FADE_DURATION * 1000))
        self.fade_animation.setEasingCurve(QEasingCurve.InOutQuad)
        
        # Timer for hiding quotes
        self.quote_timer = QTimer()
        self.quote_timer.setSingleShot(True)
        self.quote_timer.timeout.connect(self.hide_quote)
        
        if config.DEBUG_MODE:
            print("[MirrorGUI] UI initialized")
    
    def resizeEvent(self, event):
        """Handle window resize"""
        super().resizeEvent(event)
        
        # Resize mirror frame
        if self.mirror_frame is not None:
            self.mirror_frame.setGeometry(0, 0, self.width(), self.height())
            self.mirror_frame.raise_()
        
        # Resize quote label
        margin = 100
        quote_height = 150
        if self.quote_label is not None:
            self.quote_label.setGeometry(
                margin, 
                self.height() - quote_height - margin,
                self.width() - (margin * 2),
                quote_height
            )
            self.quote_label.raise_()
    
    def update_frame(self, frame):
        """
        Update the video display with a new frame
        
        Args:
            frame (numpy.ndarray): OpenCV frame (BGR format)
        """
        if frame is None:
            return
        
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Apply subtle blur for mystical effect
        rgb_frame = cv2.GaussianBlur(rgb_frame, (3, 3), 0)
        
        # Darken edges for vignette effect
        rgb_frame = self._apply_vignette(rgb_frame)
        
        # Convert to QImage
        h, w, ch = rgb_frame.shape
        bytes_per_line = ch * w
        qt_image = QImage(rgb_frame.data, w, h, bytes_per_line, QImage.Format_RGB888)
        
        # Scale to fit window while maintaining aspect ratio
        pixmap = QPixmap.fromImage(qt_image)
        scaled_pixmap = pixmap.scaled(
            self.video_label.size(),
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation
        )
        
        self.video_label.setPixmap(scaled_pixmap)
        # Ensure overlays stay above the video each update
        if self.mirror_frame is not None:
            self.mirror_frame.raise_()
        if self.quote_label is not None:
            self.quote_label.raise_()
    
    def _apply_vignette(self, frame):
        """
        Apply vignette effect to frame
        
        Args:
            frame (numpy.ndarray): Input frame
            
        Returns:
            numpy.ndarray: Frame with vignette
        """
        h, w = frame.shape[:2]
        
        # Create radial gradient mask
        center_x, center_y = w // 2, h // 2
        Y, X = np.ogrid[:h, :w]
        
        # Calculate distance from center
        dist_from_center = np.sqrt((X - center_x)**2 + (Y - center_y)**2)
        max_dist = np.sqrt(center_x**2 + center_y**2)
        
        # Create vignette mask (0 at edges, 1 at center)
        vignette = 1 - (dist_from_center / max_dist) * 0.5
        vignette = np.clip(vignette, 0, 1)
        
        # Apply vignette
        vignetted = frame.astype(float)
        for i in range(3):  # Apply to each channel
            vignetted[:, :, i] *= vignette
        
        return vignetted.astype(np.uint8)
    
    def show_quote(self, text, emotion="neutral"):
        """
        Display a quote with fade-in animation
        
        Args:
            text (str): Quote text to display
            emotion (str): Current emotion for styling
        """
        if self.quote_visible:
            # If quote is already showing, hide it first
            self.hide_quote()
            QTimer.singleShot(int(config.QUOTE_FADE_DURATION * 1000), 
                            lambda: self._show_quote_internal(text, emotion))
        else:
            self._show_quote_internal(text, emotion)
    
    def _show_quote_internal(self, text, emotion):
        """Internal method to show quote"""
        self.quote_label.setText(text)
        self.current_emotion = emotion
        
        # Update glow color
        self.mirror_frame.set_glow_color(emotion)
        self.mirror_frame.set_glow_intensity(0.8)
        
        # Fade in
        self.fade_animation.stop()
        self.fade_animation.setStartValue(0.0)
        self.fade_animation.setEndValue(1.0)
        self.fade_animation.start()
        
        self.quote_visible = True
        
        # Schedule hide
        self.quote_timer.start(int(config.QUOTE_DISPLAY_TIME * 1000))
        
        if config.DEBUG_MODE:
            print(f"[MirrorGUI] Showing quote: '{text[:50]}...'")
    
    def hide_quote(self):
        """Hide the quote with fade-out animation"""
        if not self.quote_visible:
            return
        
        # Fade out
        self.fade_animation.stop()
        self.fade_animation.setStartValue(1.0)
        self.fade_animation.setEndValue(0.0)
        self.fade_animation.start()
        
        # Reduce glow
        self.mirror_frame.set_glow_intensity(0.3)
        
        self.quote_visible = False
        
        if config.DEBUG_MODE:
            print("[MirrorGUI] Hiding quote")
    
    def update_emotion(self, emotion):
        """
        Update the visual style based on emotion
        
        Args:
            emotion (str): Current emotion
        """
        if emotion != self.current_emotion:
            self.current_emotion = emotion
            self.mirror_frame.set_glow_color(emotion)
            
            if config.DEBUG_MODE:
                print(f"[MirrorGUI] Emotion updated: {emotion}")
    
    def show_intro_message(self, message):
        """
        Show introductory message
        
        Args:
            message (str): Intro message
        """
        self.show_quote(message, "neutral")
    
    def keyPressEvent(self, event):
        """Handle key presses"""
        if event.key() == Qt.Key_Escape or event.key() == Qt.Key_Q:
            self.close()
        elif event.key() == Qt.Key_F11:
            if self.isFullScreen():
                self.showNormal()
            else:
                self.showFullScreen()


def create_gui_app():
    """
    Create and return the GUI application
    
    Returns:
        tuple: (QApplication, MirrorGUI)
    """
    app = QApplication(sys.argv)
    gui = MirrorGUI()
    return app, gui


if __name__ == "__main__":
    # Test the GUI
    print("=== MirrorJudge GUI Test ===")
    print("Press ESC or Q to quit\n")
    
    app, gui = create_gui_app()
    gui.show()
    
    # Test with a sample quote
    QTimer.singleShot(1000, lambda: gui.show_intro_message(
        "In every reflection, there is a part of you you have yet to face…"
    ))
    
    # Test emotion change
    QTimer.singleShot(5000, lambda: gui.show_quote(
        "Your happiness radiates like the sun!", "happy"
    ))
    
    sys.exit(app.exec_())
