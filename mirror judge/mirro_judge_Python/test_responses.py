"""
Test script for Magic Mirror responses
اختبار ردود المرآة السحرية
"""

from responses import ResponseGenerator
import time

def test_responses():
    """Test all emotion responses"""
    print("=" * 50)
    print("🪞 Magic Mirror Response Test 🪞")
    print("=" * 50)
    print()
    
    generator = ResponseGenerator()
    
    # Test intro
    print("INTRO MESSAGE:")
    intro = generator.get_intro_message()
    print(f"  {intro}")
    print()
    
    # Test each emotion
    emotions = ['happy', 'sad', 'angry', 'surprise', 'fear', 'disgust', 'neutral']
    
    for emotion in emotions:
        print(f"{emotion.upper()}:")
        for i in range(3):  # Show 3 examples per emotion
            response = generator.get_response(emotion)
            print(f"  {i+1}. {response}")
        print()
        time.sleep(0.5)  # Small delay for readability
    
    print("=" * 50)
    print("Test completed successfully!")
    print("=" * 50)

if __name__ == "__main__":
    test_responses()
