# Mental health tips organized by category
HEALTH_TIPS = {
    "anxiety": [
        "Practice deep breathing: Inhale for 4 counts, hold for 4, exhale for 6",
        "Try the 5-4-3-2-1 grounding technique: 5 things you see, 4 you hear, 3 you touch, 2 you smell, 1 you taste",
        "Progressive muscle relaxation: Tense and release each muscle group",
        "Limit caffeine intake, especially in the afternoon and evening",
        "Create a worry journal - write down anxious thoughts to externalize them",
        "Practice mindfulness meditation for 5-10 minutes daily",
        "Exercise regularly - even a 10-minute walk can help reduce anxiety",
        "Establish a consistent sleep schedule and bedtime routine"
    ],
    
    "depression": [
        "Maintain a daily routine, even a simple one helps provide structure",
        "Try to get sunlight exposure, especially in the morning",
        "Engage in activities you used to enjoy, even if they don't feel appealing now",
        "Connect with friends or family, even if it's just a text message",
        "Practice self-compassion - treat yourself as you would a good friend",
        "Set small, achievable goals for each day",
        "Consider keeping a gratitude journal - write down 3 things daily",
        "Eat nutritious meals regularly, even when appetite is low"
    ],
    
    "stress": [
        "Take regular breaks during work or study sessions",
        "Practice time management and prioritize important tasks",
        "Learn to say 'no' to additional commitments when overwhelmed",
        "Try stress-reducing activities like yoga, meditation, or reading",
        "Maintain social connections and don't isolate yourself",
        "Get adequate sleep - aim for 7-9 hours per night",
        "Exercise regularly to release physical tension",
        "Consider talking to someone you trust about your stressors"
    ],
    
    "general": [
        "Practice regular self-care activities that bring you joy",
        "Maintain healthy boundaries in relationships and work",
        "Stay connected with supportive friends and family",
        "Engage in activities that give you a sense of purpose",
        "Be patient with yourself during difficult times",
        "Celebrate small victories and progress",
        "Remember that seeking help is a sign of strength, not weakness",
        "Focus on what you can control and accept what you cannot"
    ]
}

# Crisis-related keywords for safety detection
CRISIS_KEYWORDS = [
    "suicide", "suicidal", "kill myself", "end my life", "want to die",
    "not worth living", "better off dead", "end it all", "can't go on",
    "hopeless", "worthless", "give up", "no point", "hurt myself",
    "self harm", "cut myself", "overdose", "ending it", "no way out",
    "can't take it", "done with life", "wish I was dead", "kill me",
    "hate myself", "disappear forever", "no reason to live"
]

# Safety messages and resources for crisis situations
SAFETY_MESSAGES = {
    "immediate_support": """
🚨 **I'm concerned about you and want to help.**

It sounds like you're going through an incredibly difficult time. Your life has value, and there are people who want to support you.

**Please reach out for immediate help:**
• **National Suicide Prevention Lifeline**: 988 (US)
• **Crisis Text Line**: Text HOME to 741741
• **Emergency Services**: 911
• **International Crisis Lines**: https://findahelpline.com

**You are not alone.** These feelings can be temporary, even when they feel overwhelming.
""",
    
    "follow_up": """
Would you like to talk about what's making you feel this way? I'm here to listen without judgment.

If you're not ready to talk now, please save these resources:
• SAMHSA National Helpline: 1-800-662-4357
• Crisis Counselor Chat: https://suicidepreventionlifeline.org/chat/
• Local mental health services: 211 (dial 2-1-1)
"""
}

# Therapeutic conversation prompts and templates
MENTAL_HEALTH_PROMPTS = {
    "empathy_template": """
You are a compassionate mental health support assistant. The user has shared: "{user_input}"

Respond with empathy and understanding. Acknowledge their feelings, provide gentle support, 
and suggest helpful coping strategies if appropriate. Never diagnose or provide medical advice.
Always encourage professional help when needed.

Response:
""",
    
    "active_listening": """
Based on what the user shared: "{user_input}"

Practice active listening by:
1. Reflecting back what you heard
2. Validating their emotions
3. Asking a gentle follow-up question
4. Offering support without judgment

Your empathetic response:
""",
    
    "coping_strategies": """
The user is experiencing: {emotion_detected}

Provide 2-3 specific, actionable coping strategies that are:
- Evidence-based and practical
- Appropriate for their situation
- Easy to implement immediately
- Encouraging and hopeful

Strategies:
""",
}
