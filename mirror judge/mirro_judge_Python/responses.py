"""
Dialogue Module for MirrorJudge
Contains emotion-to-text mapping with philosophical and sarcastic responses
"""

import random


class ResponseGenerator:
    """
    Generates philosophical responses based on detected emotions.
    Each emotion has multiple responses for natural variation.
    """
    
    def __init__(self):
        """Initialize the response database"""
        self.responses = {
            'intro': [
                "في كل انعكاس، هناك جزء منك لم تواجهه بعد",
                "الوقت يمر، ولكنك تتوقف لتسأل: من أنا حقاً؟",
                "المرآة صادقة، لكنها تكذب فقط حول ما نرفض الاعتراف به",
                "كل وجه ترتديه يحكي قصة، حتى تلك التي لم تكتبها بعد",
                "الجمال الحقيقي قد يكون رؤية نفسك بعيون تعرفك دون كلمات",
                "In every reflection, there is a part of you you have yet to face…",
                "Time flows, yet you pause to ask: Who am I, really?",
                "The mirror is honest, but it only lies about what we refuse to admit."
            ],
            
            'happy': [
                "السعادة ليست وجهاً نرتديه، بل لحظة نختار أن نعيشها",
                "ابتسامتك اليوم تخبر الغد أن العالم لا يزال جميلاً",
                "عندما تبتسم، قد تغير العالم دون أن تحرك شيئاً",
                "الفرح يبدأ من الداخل وينتشر للخارج دون استئذان",
                "حتى أصغر ابتسامة يمكنها تحويل لحظة مظلمة إلى نور",
                "Happiness is not a face we wear, but a moment we choose to live.",
                "Your smile today tells tomorrow that the world is still beautiful.",
                "Joy begins inside and radiates outwards without permission."
            ],
            
            'sad': [
                "الحزن ليس النهاية، بل نافذة لفهم عمق روحك",
                "الدموع غالباً ما تكتب ما لا تستطيع الكلمات التعبير عنه",
                "في صمت الألم، نجد حقائق تجاهلناها طويلاً",
                "كل جرح يترك علامة حكمة لا يملكها الآخرون",
                "حتى في الظلام، شعاع صغير من فهم الذات ينتظر من يراه",
                "Sadness is not the end, but a window to understand the depth of your soul.",
                "Tears often write what words cannot express.",
                "Your sorrow is valid, and it will pass like clouds before the sun."
            ],
            
            'surprise': [
                "Astonishment reveals that life is bigger than we imagine.",
                "A moment of surprise reminds us we are just a small part of the universe.",
                "The universe is full of secrets, and every wonder is an invitation to explore.",
                "Even the most ordinary things can hide incredible magic.",
                "Surprise is the beginning of wisdom; the more you wonder, the more you learn.",
                "In your amazement, you glimpse the infinite possibilities of existence.",
                "Wonder is the first step toward understanding the mysteries around us."
            ],
            
            'angry': [
                "الغضب يعلمنا حدودنا قبل أن يعلمنا السيطرة على العالم",
                "كل عاطفة قوية هي مرآة تعكس ضعفنا، وليس قوتنا",
                "الصمت أحياناً أقوى من صرخة الغضب",
                "الغضب يمر، لكن الفهم يبقى ويخلق السلام الداخلي",
                "النصر الحقيقي هو إتقان النفس، وليس هيمنة الآخرين",
                "Anger teaches us our limits before teaching us control over the world.",
                "True victory is mastering oneself, not dominating others.",
                "Channel this fire into purpose, and watch mountains move."
            ],
            
            'neutral': [
                "أحياناً، الثبات هو أوضح أشكال التفكير",
                "الحياد هو التوقف بين الفوضى والوضوح",
                "الوجه الهادئ غالباً ما يخفي أعمق فهم",
                "في الحياد، نرى العالم كما هو حقاً، دون حكم",
                "التوازن ليس غياب العاطفة، بل إتقانها",
                "Sometimes, being still is the clearest form of thought.",
                "Balance is not the absence of emotion, but the mastery of it.",
                "Your composure is a strength that few possess."
            ],
            
            'fear': [
                "Fear is the shadow that proves light exists within you.",
                "Courage is not the absence of fear, but action despite it.",
                "What frightens you today may empower you tomorrow.",
                "In facing your fears, you discover your true strength.",
                "Fear is a compass pointing toward growth."
            ],
            
            'disgust': [
                "Disgust reveals your standards and what you will not tolerate.",
                "Your rejection of the unacceptable defines your character.",
                "Sometimes revulsion is wisdom protecting you from harm.",
                "Know what repels you, and you know what you value.",
                "Your discernment is a gift; use it wisely."
            ]
        }
        
        # Track last response to avoid immediate repetition
        self.last_response = {}
    
    def get_intro_message(self):
        """
        Get a random introductory philosophical message
        
        Returns:
            str: Introductory message
        """
        return random.choice(self.responses['intro'])
    
    def get_response(self, emotion):
        """
        Get a random response for the given emotion
        
        Args:
            emotion (str): Detected emotion (happy, sad, angry, etc.)
            
        Returns:
            str: Philosophical response matching the emotion
        """
        # Normalize emotion to lowercase
        emotion = emotion.lower()
        
        # Default to neutral if emotion not recognized
        if emotion not in self.responses:
            emotion = 'neutral'
        
        # Get available responses for this emotion
        available_responses = self.responses[emotion].copy()
        
        # Try to avoid repeating the last response for this emotion
        if emotion in self.last_response and self.last_response[emotion] in available_responses:
            if len(available_responses) > 1:
                available_responses.remove(self.last_response[emotion])
        
        # Select random response
        response = random.choice(available_responses)
        
        # Store for next time
        self.last_response[emotion] = response
        
        return response
    
    def get_all_emotions(self):
        """
        Get list of all supported emotions
        
        Returns:
            list: List of emotion names
        """
        return [key for key in self.responses.keys() if key != 'intro']


# Standalone function for easy import
def get_random_response(emotion):
    """
    Convenience function to get a random response without creating an instance
    
    Args:
        emotion (str): Detected emotion
        
    Returns:
        str: Random philosophical response
    """
    generator = ResponseGenerator()
    return generator.get_response(emotion)


if __name__ == "__main__":
    # Test the response generator
    print("=== MirrorJudge Response Generator Test ===\n")
    
    generator = ResponseGenerator()
    
    # Test intro
    print("INTRO MESSAGE:")
    print(f"  {generator.get_intro_message()}\n")
    
    # Test each emotion
    emotions = generator.get_all_emotions()
    for emotion in emotions:
        print(f"{emotion.upper()}:")
        for i in range(2):  # Show 2 examples per emotion
            print(f"  {i+1}. {generator.get_response(emotion)}")
        print()
