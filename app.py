import gradio as gr
import logging
from datetime import datetime
import json
import os
from typing import List, Dict, Any, Optional
import time
import re

# Core imports
from langchain.memory import ConversationBufferWindowMemory
from langchain.agents import initialize_agent, AgentType
from langchain.tools import Tool
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from langchain.llms.base import LLM
from langchain.callbacks import get_openai_callback

# Vector store and embeddings
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.vectorstores import FAISS
from langchain.text_splitter import RecursiveCharacterTextSplitter

# Transformers and ML
from transformers import (
    AutoTokenizer, 
    AutoModelForCausalLM, 
    AutoModelForSequenceClassification,
    pipeline
)
import torch

# Local imports
from config import *
from health_data import HEALTH_TIPS, CRISIS_KEYWORDS, SAFETY_MESSAGES, MENTAL_HEALTH_PROMPTS
from crisis_detection import CrisisDetector, create_safety_response

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MentalHealthLLM(LLM):
    """Custom LLM wrapper for mental health conversations"""
    
    def __init__(self):
        super().__init__()
        self.tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
        self.model = AutoModelForCausalLM.from_pretrained(
            MODEL_NAME,
            torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
            device_map="auto" if torch.cuda.is_available() else None
        )
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        
        # Add padding token if missing
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
    
    def _call(self, prompt: str, stop: Optional[List[str]] = None) -> str:
        """Generate response using the mental health model"""
        try:
            # Prepare mental health system prompt
            system_prompt = """You are a compassionate AI mental health assistant. 
            Provide empathetic, supportive responses. Never provide medical diagnoses. 
            Always encourage professional help when needed. Be warm and understanding."""
            
            full_prompt = f"{system_prompt}\n\nUser: {prompt}\nAssistant:"
            
            inputs = self.tokenizer(
                full_prompt, 
                return_tensors="pt", 
                truncation=True, 
                max_length=512,
                padding=True
            ).to(self.device)
            
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=MAX_TOKENS,
                    temperature=TEMPERATURE,
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id,
                    repetition_penalty=1.1
                )
            
            response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            # Extract only the assistant's response
            response = response.split("Assistant:")[-1].strip()
            
            return response
            
        except Exception as e:
            logger.error(f"Error in LLM call: {e}")
            return "I'm here to support you. Could you please rephrase your question?"
    
    @property
    def _llm_type(self) -> str:
        return "mental_health_llm"

class MentalHealthChatbot:
    """Main chatbot class with agent capabilities"""
    
    def __init__(self):
        self.llm = MentalHealthLLM()
        self.crisis_detector = CrisisDetector()
        self.setup_memory()
        self.setup_knowledge_base()
        self.setup_agent()
        self.conversation_history = []
        
    def setup_memory(self):
        """Initialize conversation memory"""
        self.memory = ConversationBufferWindowMemory(
            k=5,  # Remember last 5 exchanges
            memory_key="chat_history",
            return_messages=True
        )
    
    def setup_knowledge_base(self):
        """Setup FAISS vector database with mental health knowledge"""
        try:
            # Load knowledge base
            knowledge_file = "mental_health_knowledge.json"
            if os.path.exists(knowledge_file):
                with open(knowledge_file, 'r') as f:
                    knowledge_data = json.load(f)
            else:
                knowledge_data = {"tips": HEALTH_TIPS}
            
            # Create documents from knowledge
            documents = []
            for category, tips in knowledge_data.get("tips", {}).items():
                for tip in tips:
                    documents.append(f"Category: {category}\n{tip}")
            
            # Split documents
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=500,
                chunk_overlap=50
            )
            texts = text_splitter.split_documents([
                type('Doc', (), {'page_content': doc, 'metadata': {}})() 
                for doc in documents
            ])
            
            # Create embeddings and vector store
            embeddings = HuggingFaceEmbeddings(
                model_name="sentence-transformers/all-MiniLM-L6-v2"
            )
            self.vectorstore = FAISS.from_documents(texts, embeddings)
            
        except Exception as e:
            logger.error(f"Error setting up knowledge base: {e}")
            self.vectorstore = None
    
    def setup_agent(self):
        """Initialize the LangChain agent with tools"""
        tools = [
            Tool(
                name="Mental Health Tips",
                func=self.get_health_tips,
                description="Get mental health tips and coping strategies"
            ),
            Tool(
                name="Mood Tracker",
                func=self.track_mood,
                description="Track user mood and suggest activities"
            ),
            Tool(
                name="Resource Finder",
                func=self.find_resources,
                description="Find mental health resources and helplines"
            )
        ]
        
        self.agent = initialize_agent(
            tools=tools,
            llm=self.llm,
            agent=AgentType.CONVERSATIONAL_REACT_DESCRIPTION,
            memory=self.memory,
            verbose=True,
            handle_parsing_errors=True
        )
    
    def get_health_tips(self, query: str) -> str:
        """Retrieve relevant mental health tips"""
        try:
            if self.vectorstore:
                docs = self.vectorstore.similarity_search(query, k=3)
                tips = "\n\n".join([doc.page_content for doc in docs])
                return f"Here are some helpful tips:\n\n{tips}"
            else:
                # Fallback to static tips
                for category, tips in HEALTH_TIPS.items():
                    if any(keyword in query.lower() for keyword in [category.lower()]):
                        return f"Here are some {category} tips:\n" + "\n".join(tips[:3])
                return "Here are some general wellness tips:\n" + "\n".join(HEALTH_TIPS["general"][:3])
        except Exception as e:
            logger.error(f"Error getting health tips: {e}")
            return "I'm here to help. Could you tell me more about what you're going through?"
    
    def track_mood(self, mood_input: str) -> str:
        """Simple mood tracking and suggestions"""
        mood_keywords = {
            "sad": "depression",
            "anxious": "anxiety", 
            "stressed": "stress",
            "angry": "anger",
            "happy": "positive",
            "worried": "anxiety"
        }
        
        detected_mood = "general"
        for keyword, mood in mood_keywords.items():
            if keyword in mood_input.lower():
                detected_mood = mood
                break
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        
        if detected_mood in HEALTH_TIPS:
            tips = HEALTH_TIPS[detected_mood][:2]
            response = f"I've noted your mood at {timestamp}. Here are some suggestions:\n"
            response += "\n".join([f"• {tip}" for tip in tips])
        else:
            response = f"Thank you for sharing how you're feeling at {timestamp}. "
            response += "Remember that all feelings are valid, and I'm here to support you."
        
        return response
    
    def find_resources(self, query: str) -> str:
        """Provide mental health resources"""
        resources = {
            "crisis": [
                "🆘 National Suicide Prevention Lifeline: 988",
                "🆘 Crisis Text Line: Text HOME to 741741",
                "🆘 International Association for Suicide Prevention: https://www.iasp.info/resources/Crisis_Centres/"
            ],
            "therapy": [
                "🧠 Psychology Today: Find a therapist directory",
                "🧠 BetterHelp: Online therapy platform", 
                "🧠 SAMHSA Treatment Locator: https://findtreatment.samhsa.gov/"
            ],
            "support": [
                "👥 NAMI Support Groups: https://nami.org/Support-Education",
                "👥 Mental Health America: https://mhanational.org/",
                "👥 7 Cups: Free emotional support"
            ]
        }
        
        query_lower = query.lower()
        if any(word in query_lower for word in ["crisis", "emergency", "suicide", "help"]):
            return "🚨 **Crisis Resources:**\n" + "\n".join(resources["crisis"])
        elif any(word in query_lower for word in ["therapy", "therapist", "counselor"]):
            return "**Therapy Resources:**\n" + "\n".join(resources["therapy"])
        else:
            return "**Mental Health Resources:**\n" + "\n".join(resources["support"])
    
    def detect_intent_and_keywords(self, message: str) -> Dict[str, Any]:
        """Analyze message for mental health keywords and sentiment"""
        keywords = {
            "anxiety": ["anxious", "panic", "worry", "fear", "nervous"],
            "depression": ["sad", "depressed", "hopeless", "empty", "down"],
            "stress": ["stressed", "overwhelmed", "pressure", "tense"],
            "crisis": CRISIS_KEYWORDS
        }
        
        detected_keywords = []
        intent = "general"
        
        message_lower = message.lower()
        for category, words in keywords.items():
            if any(word in message_lower for word in words):
                detected_keywords.append(category)
                intent = category
        
        return {
            "intent": intent,
            "keywords": detected_keywords,
            "crisis_detected": self.crisis_detector.detect_crisis(message)
        }
    
    def generate_response(self, message: str, history: List[List[str]]) -> str:
        """Main response generation with safety checks"""
        try:
            # Analyze message
            analysis = self.detect_intent_and_keywords(message)
            
            # Handle crisis situations
            if analysis["crisis_detected"]:
                return create_safety_response()
            
            # Use agent for complex conversations
            if len(self.conversation_history) > 2 or analysis["intent"] != "general":
                response = self.agent.run(input=message)
            else:
                # Direct LLM for simple conversations
                response = self.llm(message)
            
            # Log conversation
            self.conversation_history.append({
                "timestamp": datetime.now().isoformat(),
                "user": message,
                "assistant": response,
                "analysis": analysis
            })
            
            return response
            
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return "I'm here to listen and support you. Could you tell me more about how you're feeling today?"

# Initialize chatbot
chatbot = MentalHealthChatbot()

def chat_interface(message, history):
    """Gradio chat interface function"""
    if not message.strip():
        return "I'm here when you're ready to talk. How are you feeling today?"
    
    response = chatbot.generate_response(message, history)
    return response

def clear_conversation():
    """Clear conversation history and memory"""
    chatbot.conversation_history = []
    chatbot.memory.clear()
    return []

# Create Gradio interface
with gr.Blocks(
    title="Mental Health Support Chatbot",
    theme=gr.themes.Soft(),
    css="""
    .gradio-container {
        max-width: 800px !important;
        margin: auto !important;
    }
    .chat-message {
        padding: 10px !important;
        margin: 5px !important;
        border-radius: 10px !important;
    }
    """
) as demo:
    
    gr.Markdown("""
    # 🧠 Mental Health Support Chatbot
    ### *Compassionate AI-powered mental wellness companion*
    
    Welcome to your personal mental health support assistant. This chatbot provides:
    - 💭 Empathetic conversation and active listening
    - 🛠️ Coping strategies and wellness tips  
    - 📊 Simple mood tracking
    - 🆘 Crisis support and resource connections
    
    **⚠️ Important**: This is not a substitute for professional mental health care. 
    In crisis situations, please contact emergency services or crisis hotlines immediately.
    """)
    
    chatbot_interface = gr.ChatInterface(
        fn=chat_interface,
        chatbot=gr.Chatbot(
            height=500,
            placeholder="Hi! I'm here to listen and support you. How are you feeling today? 💙",
            show_copy_button=True
        ),
        textbox=gr.Textbox(
            placeholder="Share your thoughts, feelings, or ask for support...",
            container=False,
            scale=7
        ),
        submit_btn="Send 💌",
        retry_btn="Try Again 🔄",
        undo_btn="Undo ↩️", 
        clear_btn="New Conversation 🆕",
        examples=[
            "I'm feeling anxious about work tomorrow",
            "Can you give me some tips for managing stress?",
            "I'm having trouble sleeping lately",
            "I feel overwhelmed and don't know what to do",
            "What are some good coping strategies?",
            "I need someone to talk to"
        ]
    )
    
    with gr.Row():
        with gr.Column():
            gr.Markdown("### 🆘 Crisis Resources")
            gr.Markdown("""
            - **Suicide Prevention**: 988 or 1-800-273-8255
            - **Crisis Text Line**: Text HOME to 741741  
            - **Emergency**: 911
            """)
        
        with gr.Column():
            gr.Markdown("### ℹ️ About This Bot")
            gr.Markdown("""
            Built with LangChain agents, HuggingFace transformers, 
            and FAISS vector database for IBM AI certification.
            """)

if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=True,
        debug=True
    )