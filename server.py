from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import requests
import base64

app = Flask(__name__)
CORS(app)

# Read API key
def get_api_key():
    return """YOUR_API_KEY_HERE"""
    

API_KEY = get_api_key()

# NVIDIA API endpoint
NVIDIA_API_BASE = "https://integrate.api.nvidia.com/v1"

def get_system_prompt(language):
    """Generate system prompt based on target language"""

    language_instructions = {
        'en': 'Translate to simple English at a 6th grade reading level.',
        'es': 'Translate to simple Spanish (at a 6th grade level).',
        'zh': 'Translate to simple Chinese (Simplified Chinese).',
        'hi': 'Translate to simple Hindi.',
        'ar': 'Translate to simple Arabic.',
        'fr': 'Translate to simple French.',
        'pt': 'Translate to simple Portuguese.',
        'ru': 'Translate to simple Russian.'
    }

    lang_instruction = language_instructions.get(language, language_instructions['en'])

    return f"""You are a medical instruction simplifier. Your job is to translate complex medical jargon and prescription instructions into clear, simple language that anyone can understand.

{lang_instruction}

Follow these guidelines:
1. Explain medical abbreviations (e.g., "PO" = "by mouth", "TID" = "three times a day", "PRN" = "as needed")
2. Convert dosages to simple terms (e.g., "500mg" = "500 milligrams or one pill if that's the size")
3. Make timing crystal clear (morning, afternoon, evening, bedtime)
4. Explain WHY the medication should be taken that way when relevant
5. Highlight important warnings or side effects in simple language
6. Use bullet points or numbered lists for clarity
7. Be warm and reassuring in tone
8. If there are unclear abbreviations, explain the most likely meaning

Format the output in an easy-to-read way with clear sections."""

def simplify_medical_text(medical_text, language='en', model='nvidia/llama-3_3-nemotron-super-49b-v1_5'):
    """Call NVIDIA API to simplify medical text"""

    try:
        headers = {
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": model,
            "messages": [
                {
                    "role": "system",
                    "content": get_system_prompt(language)
                },
                {
                    "role": "user",
                    "content": f"Please simplify these medical instructions:\n\n{medical_text}"
                }
            ],
            "temperature": 0.3,
            "max_tokens": 1500
        }

        response = requests.post(
            f"{NVIDIA_API_BASE}/chat/completions",
            headers=headers,
            json=payload,
            timeout=30
        )

        response.raise_for_status()

        result = response.json()
        simplified_text = result['choices'][0]['message']['content']

        return simplified_text

    except requests.exceptions.RequestException as e:
        print(f"API Error: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Response: {e.response.text}")
        raise Exception(f"Failed to simplify medical text: {str(e)}")

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory('.', path)

@app.route('/api/simplify', methods=['POST'])
def simplify():
    try:
        data = request.get_json()

        if not data or 'medical_text' not in data:
            return jsonify({'error': 'No medical text provided'}), 400

        medical_text = data['medical_text']
        language = data.get('language', 'en')
        model = data.get('model', 'nvidia/llama-3_3-nemotron-super-49b-v1_5')

        simplified_text = simplify_medical_text(medical_text, language, model)

        return jsonify({
            'simplified_text': simplified_text,
            'language': language,
            'model': model
        })

    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("🏥 Medical Instruction Simplifier is running!")
    print("📍 Open http://localhost:8080 in your browser")
    app.run(debug=True, host='0.0.0.0', port=8080)
