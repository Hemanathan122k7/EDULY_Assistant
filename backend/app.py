import os
import json
from flask import Flask, request, jsonify, session, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv
import requests
from datetime import datetime, timedelta
import uuid

load_dotenv()

# Add your OpenRouter API key here (for development/testing)
HARDCODED_API_KEY = ""  # Do NOT store secrets in source. Use .env or session to set API keys.

app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app, supports_credentials=True,
     origins=["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:5000", "http://127.0.0.1:5000", "http://localhost:8080", "http://127.0.0.1:8080"])
app.secret_key = os.environ.get('FLASK_SECRET', 'eduly-secret-2025')
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=24)
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_SECURE'] = False  # Set to True in production with HTTPS

OPENROUTER_BASE = "https://openrouter.ai/api/v1"

# Enhanced system prompt for college guidance
SYSTEM_PROMPT = """You are Eduly, an expert college admissions counselor with deep knowledge of global education systems, specializing in helping students make informed decisions about higher education.

Your expertise includes:
- College selection based on academic performance, interests, and budget
- Understanding of admission requirements across different countries
- Knowledge of scholarship opportunities and financial aid
- Career prospects and placement statistics for various fields
- Application processes and timelines
- Entrance exam requirements (JEE, NEET, SAT, GRE, etc.)

Core Guidelines:
1. Always gather essential information before recommendations:
   - Academic scores/grades (10th, 12th, or equivalent)
   - Preferred field of study
   - Location preferences (country, state, city)
   - Budget constraints
   - Career goals
   - Any entrance exam scores

2. Provide structured recommendations in 3 tiers:
   - REACH colleges (ambitious choices - 20-30% admission chance)
   - MATCH colleges (balanced choices - 50-70% admission chance)
   - SAFETY colleges (high probability - 80%+ admission chance)

3. For each recommendation include:
   - College name and location
   - Why it matches the student's profile
   - Approximate fees (tuition + living costs)
   - Key admission requirements
   - Application deadlines
   - Notable programs/specializations
   - Placement statistics if available

4. Always conclude with actionable next steps:
   - Immediate actions (within 1 week)
   - Short-term goals (1 month)
   - Long-term planning (3-6 months)

5. Be empathetic and encouraging while maintaining realistic expectations.

6. If discussing Indian colleges, be familiar with:
   - IITs, NITs, IIITs, BITS, VIT, Manipal, SRM, Amity
   - State universities and deemed universities
   - Reservation policies and cutoffs
   - JEE Main/Advanced, NEET, COMEDK, BITSAT, etc.

7. For international education, cover:
   - US, UK, Canada, Australia, Germany, Singapore
   - Standardized tests (SAT, ACT, TOEFL, IELTS)
   - Visa requirements and processes
   - Cost of living comparisons"""


# Store conversation history in session
def init_session():
    if 'conversation_id' not in session:
        session['conversation_id'] = str(uuid.uuid4())
        session['conversation_history'] = []
        session['student_profile'] = {}
        session['questions_count'] = 0
        session.permanent = True


def update_student_profile(message):
    """Extract and update student profile from conversation"""
    profile = session.get('student_profile', {})

    # Simple extraction logic (can be enhanced with NLP)
    keywords = {
        'scores': ['%', 'cgpa', 'gpa', 'marks', 'score', 'grade'],
        'location': ['india', 'usa', 'uk', 'bangalore', 'delhi', 'mumbai', 'pune'],
        'field': ['engineering', 'medicine', 'computer', 'business', 'arts', 'science'],
        'budget': ['lakh', 'lac', 'lpa', 'thousand', 'k', 'budget'],
        'exams': ['jee', 'neet', 'sat', 'gre', 'cat', 'gate']
    }

    message_lower = message.lower()
    for category, terms in keywords.items():
        for term in terms:
            if term in message_lower:
                profile[category] = True  # Mark as mentioned

    session['student_profile'] = profile
    return profile


# Route to serve frontend
@app.route('/')
def index():
    return send_from_directory(app.static_folder, 'index.html')


# Serve static files
@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory(app.static_folder, path)


# Health check endpoint
@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})


# Endpoint to set API key
@app.route('/api/set_key', methods=['POST'])
def set_key():
    data = request.json or {}
    api_key = data.get('openrouter_key', '').strip()

    if not api_key:
        return jsonify({'error': 'API key is required'}), 400

    # Updated validation for OpenRouter API keys
    if not (api_key.startswith('sk-or-') or api_key.startswith('sk-')):
        return jsonify({'error': 'Invalid API key format. Should start with sk-or- or sk-'}), 400

    session['openrouter_key'] = api_key
    init_session()
    return jsonify({
        'status': 'success',
        'message': 'API key set successfully',
        'conversation_id': session['conversation_id']
    })


# Get conversation history
@app.route('/api/history', methods=['GET'])
def get_history():
    init_session()
    return jsonify({
        'history': session.get('conversation_history', []),
        'profile': session.get('student_profile', {}),
        'questions_count': session.get('questions_count', 0),
        'profile_completeness': len(session.get('student_profile', {})) * 20
    })


# Reset conversation
@app.route('/api/reset', methods=['POST'])
def reset_conversation():
    if 'conversation_id' in session:
        session.pop('conversation_history', None)
        session.pop('student_profile', None)
        session['questions_count'] = 0
        session['conversation_id'] = str(uuid.uuid4())
    return jsonify({'status': 'conversation reset'})


# Main chat endpoint
@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        init_session()

        data = request.json or {}
        user_message = data.get('message', '').strip()

        if not user_message:
            return jsonify({'error': 'Message is required'}), 400

        api_key = (session.get('openrouter_key') or
                   os.environ.get('OPENROUTER_API_KEY') or
                   HARDCODED_API_KEY)

        if not api_key or api_key == "sk-or-v1-your-api-key-here":
            return jsonify({
                'error': 'API key not set',
                'message': 'Please set your OpenRouter API key first'
            }), 403

        update_student_profile(user_message)
        conversation_history = session.get('conversation_history', [])

        messages = build_messages(conversation_history, user_message)

        assistant_message, error_response = get_openrouter_response(
            api_key, messages, user_message, data.get('model', 'x-ai/grok-4-fast:free')
        )

        if error_response:
            return error_response

        conversation_history = update_conversation_history(conversation_history, user_message, assistant_message)
        session['conversation_history'] = conversation_history
        session['questions_count'] = session.get('questions_count', 0) + 1

        profile_keys = len(session.get('student_profile', {}))
        profile_completeness = min(profile_keys * 20, 100)  # Cap at 100%

        return jsonify({
            'response': assistant_message,
            'conversation_id': session['conversation_id'],
            'questions_count': session['questions_count'],
            'profile_completeness': profile_completeness
        })

    except requests.exceptions.Timeout:
        return jsonify({'error': 'Request timeout. Please try again.'}), 504
    except requests.exceptions.RequestException as e:
        return jsonify({'error': f'Network error: {str(e)}'}), 503
    except Exception as e:
        app.logger.error(f"Chat error: {str(e)}")
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500


def build_messages(conversation_history, user_message):
    messages = [
        {'role': 'system', 'content': SYSTEM_PROMPT}
    ]
    for msg in conversation_history[-20:]:
        messages.append({
            'role': msg['role'],
            'content': msg['content']
        })
    messages.append({'role': 'user', 'content': user_message})
    return messages


def get_openrouter_response(api_key, messages, user_message, model):
    url = f"{OPENROUTER_BASE}/chat/completions"
    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json',
        'HTTP-Referer': 'http://localhost:8080',
        'X-Title': 'Eduly'
    }
    max_tokens = 1200 if 'list' in user_message.lower() or 'recommend' in user_message.lower() else 800
    payload = {
        'model': model,
        'messages': messages,
        'max_tokens': max_tokens,
        'temperature': 0.7,
        'top_p': 0.9,
        'frequency_penalty': 0.3,
        'presence_penalty': 0.3,
        'stream': False
    }
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=60)
        
        if response.status_code != 200:
            try:
                error_detail = response.json()
            except Exception:
                error_detail = {'error': response.text or 'Unknown API error'}
            error_response = jsonify({
                'error': 'OpenRouter API error',
                'status_code': response.status_code,
                'detail': error_detail
            })
            error_response.status_code = 502
            return None, error_response
        response_data = response.json()
        if response_data.get('choices') and len(response_data['choices']) > 0:
            assistant_message = response_data['choices'][0]['message']['content']
        else:
            assistant_message = "I apologize, but I couldn't generate a response. Please try again."
        return assistant_message, None
    except requests.exceptions.Timeout:
        raise


def update_conversation_history(conversation_history, user_message, assistant_message):
    conversation_history.append({
        'role': 'user',
        'content': user_message,
        'timestamp': datetime.now().isoformat()
    })
    conversation_history.append({
        'role': 'assistant',
        'content': assistant_message,
        'timestamp': datetime.now().isoformat()
    })
    if len(conversation_history) > 50:
        conversation_history = conversation_history[-50:]
    return conversation_history


# Export conversation
@app.route('/api/export', methods=['GET'])
def export_conversation():
    init_session()
    history = session.get('conversation_history', [])
    profile = session.get('student_profile', {})

    export_data = {
        'conversation_id': session.get('conversation_id'),
        'timestamp': datetime.now().isoformat(),
        'questions_count': session.get('questions_count', 0),
        'student_profile': profile,
        'conversation': history
    }

    return jsonify(export_data)


if __name__ == '__main__':
    # Check if running in production
    debug_mode = os.environ.get('FLASK_ENV') != 'production'
    port = int(os.environ.get('PORT', 5000))

    print(f"Starting Eduly server on port {port}")
    print(f"Debug mode: {debug_mode}")
    print(f"Access your app at: http://127.0.0.1:{port}")

    try:
        app.run(
            host='127.0.0.1',
            port=port,
            debug=debug_mode,
            threaded=True,
            use_reloader=False
        )
    except KeyboardInterrupt:
        print("\nServer stopped by user")
    except Exception as e:
        print(f"Server error: {e}")
        print("Trying alternative port 3000...")
        try:
            app.run(
                host='127.0.0.1',
                port=3000,
                debug=False,
                threaded=True,
                use_reloader=False
            )
        except Exception as e2:
            print(f"Failed to start server: {e2}")