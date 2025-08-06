import os
from typing import Dict, Any

# Model Configuration
MODEL_NAME = "microsoft/DialoGPT-small"  # Lightweight conversational model
BACKUP_MODEL = "distilgpt2"  # Fallback if primary model fails
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# Generation Parameters
MAX_TOKENS = 150
TEMPERATURE = 0.7
TOP_P = 0.9
TOP_K = 50
REPETITION_PENALTY = 1.1

# Memory Configuration  
MEMORY_WINDOW_SIZE = 5  # Number of conversation turns to remember
MAX_CONVERSATION_LENGTH = 20  # Maximum turns before summarization

# Vector Database Configuration
VECTOR_DB_PATH = "./mental_health_vectordb"
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
SIMILARITY_THRESHOLD = 0.7
MAX_RETRIEVED_DOCS = 3

# Crisis Detection Configuration
CRISIS_CONFIDENCE_THRESHOLD = 0.8
SAFETY_RESPONSE_ENABLED = True
LOG_CONVERSATIONS = True
LOG_FILE_PATH = "./logs/conversations.jsonl"

# API Configuration (if using external services)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
HUGGINGFACE_API_KEY = os.getenv("HUGGINGFACE_API_KEY")

# Gradio Interface Configuration
GRADIO_CONFIG = {
    "theme": "soft",
    "title": "Mental Health Support Chatbot",
    "description": "AI-powered mental wellness companion with empathetic support",
    "server_port": 7860,
    "server_name": "0.0.0.0",
    "share": True,
    "debug": False,
    "show_api": False,
    "enable_queue": True,
    "max_threads": 10
}

# File Paths
PATHS = {
    "knowledge_base": "./mental_health_knowledge.json",
    "crisis_keywords": "./crisis_keywords.txt", 
    "conversation_logs": "./logs/",
    "model_cache": "./model_cache/",
    "vector_db": "./vector_db/",
    "static_assets": "./static/"
}

# Crisis Resources
CRISIS_RESOURCES = {
    "us_suicide_prevention": "988",
    "crisis_text_line": "741741", 
    "international_helplines": "https://findahelpline.com",
    "emergency_services": "911",
    "samhsa_helpline": "1-800-662-4357"
}
