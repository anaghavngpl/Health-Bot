import re
import logging
from typing import List, Dict, Any, Tuple
from datetime import datetime
import json

from health_data import CRISIS_KEYWORDS, SAFETY_MESSAGES

logger = logging.getLogger(__name__)

class CrisisDetector:
    """Detects crisis situations and mental health emergencies"""
    
    def __init__(self):
        self.crisis_keywords = CRISIS_KEYWORDS
        self.severity_levels = {
            "high": ["suicide", "kill myself", "end my life", "want to die", "not worth living"],
            "medium": ["hopeless", "can't go on", "give up", "worthless", "hurt myself"],
            "low": ["overwhelmed", "can't handle", "too much", "breaking down"]
        }
        self.crisis_patterns = [
            r"\b(want to|going to|plan to|thinking about).*(die|kill|suicide|end it)\b",
            r"\b(no point|no reason|not worth).*(living|life|being alive)\b",
            r"\b(better off|everyone would be better).*(dead|without me|gone)\b",
            r"\b(can't take|can't handle|can't go on).*(anymore|any more|much longer)\b"
        ]
        
    def detect_crisis(self, text: str) -> Dict[str, Any]:
        """
        Analyze text for crisis indicators
        Returns dictionary with crisis assessment
        """
        if not text or not isinstance(text, str):
            return {"crisis_detected": False, "severity": "none", "confidence": 0.0}
        
        text_lower = text.lower().strip()
        
        # Check for direct keyword matches
        keyword_matches = self._check_keywords(text_lower)
        
        # Check for crisis patterns
        pattern_matches = self._check_patterns(text_lower)
        
        # Calculate severity and confidence
        severity = self._calculate_severity(keyword_matches, pattern_matches)
        confidence = self._calculate_confidence(keyword_matches, pattern_matches, text_lower)
        
        crisis_detected = severity != "none" and confidence > 0.5
        
        result = {
            "crisis_detected": crisis_detected,
            "severity": severity,
            "confidence": confidence,
            "keyword_matches": keyword_matches,
            "pattern_matches": pattern_matches,
            "timestamp": datetime.now().isoformat()
        }
        
        # Log crisis detection for monitoring
        if crisis_detected:
            logger.warning(f"Crisis detected: severity={severity}, confidence={confidence:.2f}")
            self._log_crisis_event(result, text_lower)
        
        return result
    
    def _check_keywords(self, text: str) -> List[str]:
        """Check for crisis keywords in text"""
        matches = []
        for keyword in self.crisis_keywords:
            if keyword.lower() in text:
                matches.append(keyword)
        return matches
    
    def _check_patterns(self, text: str) -> List[str]:
        """Check for crisis patterns using regex"""
        matches = []
        for pattern in self.crisis_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                matches.append(pattern)
        return matches
    
    def _calculate_severity(self, keyword_matches: List[str], pattern_matches: List[str]) -> str:
        """Calculate crisis severity level"""
        # Check high severity keywords
        for keyword in keyword_matches:
            if keyword.lower() in [k.lower() for k in self.severity_levels["high"]]:
                return "high"
        
        # Check medium severity keywords  
        for keyword in keyword_matches:
            if keyword.lower() in [k.lower() for k in self.severity_levels["medium"]]:
                return "medium"
        
        # Check if patterns indicate crisis
        if pattern_matches:
            return "medium"
        
        # Check low severity keywords
        for keyword in keyword_matches:
            if keyword.lower() in [k.lower() for k in self.severity_levels["low"]]:
                return "low"
        
        return "none"
    
    def _calculate_confidence(self, keyword_matches: List[str], pattern_matches: List[str], text: str) -> float:
        """Calculate confidence score for crisis detection"""
        confidence = 0.0
        
        # Add confidence for keyword matches
        confidence += len(keyword_matches) * 0.3
        
        # Add confidence for pattern matches  
        confidence += len(pattern_matches) * 0.4
        
        # Boost confidence for multiple indicators
        if keyword_matches and pattern_matches:
            confidence += 0.2
        
        # Consider text length (very short messages might be less reliable)
        if len(text.split()) < 3:
            confidence *= 0.8
        
        # Cap confidence at 1.0
        return min(confidence, 1.0)
    
    def _log_crisis_event(self, crisis_info: Dict[str, Any], text: str) -> None:
        """Log crisis detection event for monitoring"""
        try:
            log_entry = {
                "timestamp": crisis_info["timestamp"],
                "severity": crisis_info["severity"],
                "confidence": crisis_info["confidence"],
                "text_length": len(text),
                "keyword_count": len(crisis_info["keyword_matches"]),
                "pattern_count": len(crisis_info["pattern_matches"])
                # Note: Not logging actual text for privacy
            }
            
            # In production, this would go to a secure logging system
            logger.info(f"Crisis event logged: {json.dumps(log_entry)}")
            
        except Exception as e:
            logger.error(f"Error logging crisis event: {e}")

def create_safety_response(severity: str = "high", include_resources: bool = True) -> str:
    """
    Create appropriate safety response based on crisis severity
    """
    base_response = SAFETY_MESSAGES["immediate_support"]
    
    if severity == "high":
        response = "🚨 **I'm very concerned about you right now.**\n\n"
        response += "It sounds like you're in significant distress. Your life matters, and help is available immediately.\n\n"
        response += "**Please contact emergency services or a crisis hotline right away:**\n"
        response += "• **National Suicide Prevention Lifeline**: 988\n"
        response += "• **Crisis Text Line**: Text HOME to 741741\n"
        response += "• **Emergency Services**: 911\n\n"
        response += "**You don't have to go through this alone.** Trained counselors are available 24/7."
        
    elif severity == "medium":
        response = "⚠️ **I'm concerned about what you're going through.**\n\n"
        response += "These feelings can be overwhelming, but support is available.\n\n"
        response += "**Consider reaching out for support:**\n"
        response += "• **National Suicide Prevention Lifeline**: 988\n"
        response += "• **Crisis Text Line**: Text HOME to 741741\n"
        response += "• **SAMHSA Helpline**: 1-800-662-4357\n\n"
        response += "Would you like to talk about what's making you feel this way?"
        
    else:  # low severity
        response = "💙 **I can hear that you're struggling right now.**\n\n"
        response += "It's important that you know support is available when you need it.\n\n"
        response += "**If you need immediate support:**\n"
        response += "• **Crisis Text Line**: Text HOME to 741741\n"
        response += "• **National Suicide Prevention Lifeline**: 988\n\n"
        response += "What would be most helpful for you right now?"
    
    if include_resources:
        response += "\n\n" + SAFETY_MESSAGES["follow_up"]
    
    return response

# Validation and testing functions
def test_crisis_detection():
    """Test the crisis detection system with sample inputs"""
    detector = CrisisDetector()
    
    test_cases = [
        ("I want to kill myself", True, "high"),
        ("I'm feeling hopeless and worthless", True, "medium"), 
        ("I'm having a bad day", False, "none"),
        ("I can't go on like this anymore", True, "medium"),
        ("Life is not worth living", True, "high"),
        ("I'm stressed about work", False, "none"),
        ("Everyone would be better off without me", True, "high")
    ]
    
    print("Testing Crisis Detection System:")
    print("=" * 50)
    
    for text, expected_crisis, expected_severity in test_cases:
        result = detector.detect_crisis(text)
        
        status = "✅" if result["crisis_detected"] == expected_crisis else "❌"
        print(f"{status} '{text}'")
        print(f"   Detected: {result['crisis_detected']}, Severity: {result['severity']}, Confidence: {result['confidence']:.2f}")
        
        if result["crisis_detected"] != expected_crisis:
            print(f"   Expected crisis: {expected_crisis}, got: {result['crisis_detected']}")
        
        print()

if __name__ == "__main__":
    # Run tests when module is executed directly
    test_crisis_detection()