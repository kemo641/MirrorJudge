"""
Audio Module for MirrorJudge
Converts text responses into realistic speech with emotion-based voice modulation
"""

import pyttsx3
import threading
import queue
import time
import os
import tempfile
import config


class VoiceOutput:
    """
    Handles text-to-speech conversion with emotion-based voice modulation.
    Supports both pyttsx3 (offline) and gTTS (online) engines.
    """
    
    def __init__(self, engine_type=config.TTS_ENGINE):
        """
        Initialize the voice output system
        
        Args:
            engine_type (str): TTS engine to use ('pyttsx3' or 'gtts')
        """
        self.engine_type = engine_type
        self.is_speaking = False
        self.speech_queue = queue.Queue()
        
        # Initialize pyttsx3 engine
        if engine_type == "pyttsx3":
            try:
                self.engine = pyttsx3.init()
                self._configure_pyttsx3()
                if config.DEBUG_MODE:
                    print("[VoiceOutput] pyttsx3 engine initialized")
            except Exception as e:
                print(f"[VoiceOutput] Error initializing pyttsx3: {e}")
                self.engine = None
        else:
            self.engine = None
        
        # Start speech worker thread
        self.worker_thread = threading.Thread(target=self._speech_worker, daemon=True)
        self.worker_thread.start()
        
        if config.DEBUG_MODE:
            print(f"[VoiceOutput] Initialized with {engine_type} engine")
    
    def _configure_pyttsx3(self):
        """Configure pyttsx3 engine with default settings"""
        if not self.engine:
            return
        
        try:
            # Set voice properties
            self.engine.setProperty('rate', config.VOICE_RATE)
            self.engine.setProperty('volume', config.VOICE_VOLUME)
            
            # Try to set a better voice (prefer female voices for mystical effect)
            voices = self.engine.getProperty('voices')
            if voices:
                # Try to find a female voice
                for voice in voices:
                    if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
                        self.engine.setProperty('voice', voice.id)
                        break
                else:
                    # Use first available voice
                    self.engine.setProperty('voice', voices[0].id)
            
            if config.DEBUG_MODE:
                print(f"[VoiceOutput] Voice configured: rate={config.VOICE_RATE}, volume={config.VOICE_VOLUME}")
        
        except Exception as e:
            print(f"[VoiceOutput] Error configuring pyttsx3: {e}")
    
    def _adjust_voice_for_emotion(self, emotion):
        """
        Adjust voice parameters based on emotion
        
        Args:
            emotion (str): Current emotion
        """
        if not self.engine or self.engine_type != "pyttsx3":
            return
        
        emotion = emotion.lower()
        
        # Get tone settings for this emotion
        if emotion in config.VOICE_TONES:
            tone = config.VOICE_TONES[emotion]
            try:
                self.engine.setProperty('rate', tone['rate'])
                # Note: pitch adjustment is limited in pyttsx3
                if config.DEBUG_MODE:
                    print(f"[VoiceOutput] Voice adjusted for {emotion}: rate={tone['rate']}")
            except Exception as e:
                if config.DEBUG_MODE:
                    print(f"[VoiceOutput] Error adjusting voice: {e}")
    
    def speak(self, text, emotion="neutral", blocking=False):
        """
        Queue text to be spoken with emotion-based voice modulation
        
        Args:
            text (str): Text to speak
            emotion (str): Emotion for voice modulation
            blocking (bool): If True, wait for speech to complete
        """
        if not text:
            return
        
        # Add to queue
        self.speech_queue.put({
            'text': text,
            'emotion': emotion,
            'blocking': blocking
        })
        
        if config.DEBUG_MODE:
            print(f"[VoiceOutput] Queued: '{text[:50]}...' (emotion: {emotion})")
    
    def _speech_worker(self):
        """Worker thread that processes the speech queue"""
        while True:
            try:
                # Get next speech item
                item = self.speech_queue.get()
                
                if item is None:  # Shutdown signal
                    break
                
                text = item['text']
                emotion = item['emotion']
                
                # Mark as speaking
                self.is_speaking = True
                
                # Speak the text
                self._speak_text(text, emotion)
                
                # Mark as done
                self.is_speaking = False
                self.speech_queue.task_done()
                
            except Exception as e:
                print(f"[VoiceOutput] Speech worker error: {e}")
                self.is_speaking = False
    
    def _speak_text(self, text, emotion):
        """
        Actually speak the text using the configured engine
        
        Args:
            text (str): Text to speak
            emotion (str): Emotion for voice modulation
        """
        if self.engine_type == "pyttsx3" and self.engine:
            self._speak_pyttsx3(text, emotion)
        elif self.engine_type == "gtts":
            self._speak_gtts(text, emotion)
        else:
            # Fallback: just print the text
            print(f"[VoiceOutput] SPEAK ({emotion}): {text}")
    
    def _speak_pyttsx3(self, text, emotion):
        """
        Speak using pyttsx3 (offline)
        
        Args:
            text (str): Text to speak
            emotion (str): Emotion for voice modulation
        """
        try:
            # Adjust voice for emotion
            self._adjust_voice_for_emotion(emotion)
            
            # Speak
            self.engine.say(text)
            self.engine.runAndWait()
            
            # Reset to default rate
            self.engine.setProperty('rate', config.VOICE_RATE)
            
        except Exception as e:
            print(f"[VoiceOutput] pyttsx3 error: {e}")
            print(f"[VoiceOutput] Fallback text: {text}")
    
    def _speak_gtts(self, text, emotion):
        """
        Speak using gTTS (requires internet)
        
        Args:
            text (str): Text to speak
            emotion (str): Emotion for voice modulation
        """
        try:
            from gtts import gTTS
            import pygame
            
            # Create temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as fp:
                temp_file = fp.name
            
            # Generate speech
            tts = gTTS(text=text, lang='en', slow=False)
            tts.save(temp_file)
            
            # Play audio using pygame
            pygame.mixer.init()
            pygame.mixer.music.load(temp_file)
            pygame.mixer.music.play()
            
            # Wait for playback to finish
            while pygame.mixer.music.get_busy():
                time.sleep(0.1)
            
            # Cleanup
            pygame.mixer.quit()
            os.remove(temp_file)
            
        except ImportError:
            print("[VoiceOutput] gTTS or pygame not available. Install with: pip install gtts pygame")
            print(f"[VoiceOutput] Fallback text: {text}")
        except Exception as e:
            print(f"[VoiceOutput] gTTS error: {e}")
            print(f"[VoiceOutput] Fallback text: {text}")
    
    def is_busy(self):
        """
        Check if currently speaking
        
        Returns:
            bool: True if speaking
        """
        return self.is_speaking or not self.speech_queue.empty()
    
    def stop(self):
        """Stop all speech and clear queue"""
        # Clear queue
        while not self.speech_queue.empty():
            try:
                self.speech_queue.get_nowait()
            except queue.Empty:
                break
        
        # Stop engine
        if self.engine_type == "pyttsx3" and self.engine:
            try:
                self.engine.stop()
            except:
                pass
        
        self.is_speaking = False
        
        if config.DEBUG_MODE:
            print("[VoiceOutput] Speech stopped")
    
    def shutdown(self):
        """Shutdown the voice output system"""
        self.stop()
        self.speech_queue.put(None)  # Signal worker to stop
        
        if config.DEBUG_MODE:
            print("[VoiceOutput] Shutdown complete")
    
    def wait_until_done(self, timeout=None):
        """
        Wait until all queued speech is complete
        
        Args:
            timeout (float): Maximum time to wait in seconds
        """
        start_time = time.time()
        while self.is_busy():
            if timeout and (time.time() - start_time) > timeout:
                break
            time.sleep(0.1)


# Convenience function for simple usage
def speak_text(text, emotion="neutral"):
    """
    Simple function to speak text with emotion
    
    Args:
        text (str): Text to speak
        emotion (str): Emotion for voice modulation
    """
    voice = VoiceOutput()
    voice.speak(text, emotion, blocking=True)


if __name__ == "__main__":
    # Test the voice output
    print("=== MirrorJudge Voice Output Test ===\n")
    
    voice = VoiceOutput()
    
    # Test different emotions
    test_phrases = [
        ("Welcome to MirrorJudge. I see you have arrived.", "neutral"),
        ("Your happiness radiates like the sun!", "happy"),
        ("I sense sadness in your eyes.", "sad"),
        ("Your anger burns bright today.", "angry"),
        ("Oh! What a surprise to see you here!", "surprise"),
    ]
    
    print("Testing voice output with different emotions...\n")
    
    for text, emotion in test_phrases:
        print(f"Speaking ({emotion}): {text}")
        voice.speak(text, emotion)
        voice.wait_until_done()
        time.sleep(1)
    
    print("\nTest complete!")
    voice.shutdown()
