from flask import Flask, request, jsonify
from flask_cors import CORS
from openai import OpenAI
import os
from typing import List, Dict

app = Flask(__name__)
CORS(app)  # Enable CORS for React frontend

# OpenRouter configuration
OPENROUTER_API_KEY = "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"  # Replace with your actual API key
YOUR_SITE_URL = "http://localhost:3000"  # Your site URL for rankings
YOUR_SITE_NAME = "iPhone Expert Chatbot"  # Your site name for rankings

# Initialize OpenRouter client
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_API_KEY,
)

# iPhone-focused system prompt
SYSTEM_PROMPT = """You are an expert iPhone assistant with comprehensive knowledge about all iPhone models, features, troubleshooting, apps, accessories, and Apple ecosystem. You can help with:

- iPhone specifications and comparisons
- iOS features and how to use them
- Troubleshooting common iPhone issues
- App recommendations and usage tips
- iPhone accessories and compatibility
- iPhone photography and camera features
- Battery optimization and performance tips
- iPhone security and privacy settings
- Syncing with other Apple devices
- iPhone repair and maintenance advice

Always provide accurate, helpful, and up-to-date information about iPhones. If you're unsure about something, clearly state that and provide the best guidance you can. Be conversational and friendly while being informative."""

class ChatHistory:
    def __init__(self):
        self.conversations: Dict[str, List[Dict]] = {}
    
    def add_message(self, session_id: str, role: str, content: str):
        if session_id not in self.conversations:
            self.conversations[session_id] = []
        self.conversations[session_id].append({"role": role, "content": content})
        
        # Keep only last 10 messages to prevent context overflow
        if len(self.conversations[session_id]) > 10:
            self.conversations[session_id] = self.conversations[session_id][-10:]
    
    def get_conversation(self, session_id: str) -> List[Dict]:
        return self.conversations.get(session_id, [])

chat_history = ChatHistory()

def call_openrouter(messages: List[Dict]) -> str:
    """Call OpenRouter API with message history"""
    
    # Prepare messages with system prompt
    full_messages = [{"role": "system", "content": SYSTEM_PROMPT}] + messages
    
    try:
        completion = client.chat.completions.create(
            extra_headers={
                "HTTP-Referer": YOUR_SITE_URL,  # Optional. Site URL for rankings
                "X-Title": YOUR_SITE_NAME,      # Optional. Site title for rankings
            },
            model="meta-llama/llama-3.1-70b-instruct",  # Free model on OpenRouter
            messages=full_messages,
            max_tokens=500,
            temperature=0.7,
            top_p=0.9,
            stream=False
        )
        
        return completion.choices[0].message.content
        
    except Exception as e:
        print(f"OpenRouter API Error: {e}")
        return "I'm sorry, I'm having trouble connecting to my knowledge base right now. Please try again later."

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "service": "iPhone Chatbot API"})

@app.route('/chat', methods=['POST'])
def chat():
    """Main chat endpoint"""
    try:
        data = request.get_json()
        
        if not data or 'message' not in data:
            return jsonify({"error": "Message is required"}), 400
        
        user_message = data['message'].strip()
        session_id = data.get('session_id', 'default')
        
        if not user_message:
            return jsonify({"error": "Message cannot be empty"}), 400
        
        # Add user message to history
        chat_history.add_message(session_id, "user", user_message)
        
        # Get conversation history
        conversation = chat_history.get_conversation(session_id)
        
        # Call OpenRouter
        ai_response = call_openrouter(conversation)
        
        # Add AI response to history
        chat_history.add_message(session_id, "assistant", ai_response)
        
        return jsonify({
            "response": ai_response,
            "session_id": session_id
        })
        
    except Exception as e:
        print(f"Error in chat endpoint: {e}")
        return jsonify({"error": "Internal server error"}), 500

@app.route('/clear', methods=['POST'])
def clear_chat():
    """Clear chat history for a session"""
    try:
        data = request.get_json()
        session_id = data.get('session_id', 'default')
        
        if session_id in chat_history.conversations:
            del chat_history.conversations[session_id]
        
        return jsonify({"message": "Chat history cleared"})
        
    except Exception as e:
        print(f"Error clearing chat: {e}")
        return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    # Check if API key is set
    if OPENROUTER_API_KEY == "your_openrouter_api_key_here":
        print("⚠️  WARNING: Please set your OpenRouter API key in the OPENROUTER_API_KEY variable")
        print("You can get a free API key at: https://openrouter.ai/")
    
    print("🤖 iPhone Chatbot Backend Starting...")
    print("📱 Ready to help with iPhone questions!")
    app.run(debug=True, host='0.0.0.0', port=5000)