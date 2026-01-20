"""
Vercel Text-to-Speech API
Main application file
"""

from flask import Flask, request, Response, jsonify
from gtts import gTTS
import io
import json
import time

# Initialize Flask app
app = Flask(__name__)

# Helper function for CORS
def add_cors_headers(response):
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
    return response

@app.route('/', methods=['GET', 'POST', 'OPTIONS'])
@app.route('/api', methods=['GET', 'POST', 'OPTIONS'])
@app.route('/api/', methods=['GET', 'POST', 'OPTIONS'])
def api_root():
    """Main API endpoint"""
    if request.method == 'OPTIONS':
        response = Response()
        return add_cors_headers(response)
    
    return jsonify({
        "service": "Text-to-Speech API",
        "version": "1.0",
        "endpoints": {
            "/api/tts": "GET/POST - Convert text to speech",
            "/api/health": "GET - Health check",
            "/api/languages": "GET - Supported languages"
        },
        "usage": {
            "GET": "/api/tts?text=Hello&lang=en",
            "POST": "Send JSON: {'text':'Hello','lang':'en'}"
        },
        "example": "https://your-vercel-app.vercel.app/api/tts?text=Hello%20World"
    })

@app.route('/api/health', methods=['GET', 'OPTIONS'])
def health_check():
    """Health check endpoint"""
    if request.method == 'OPTIONS':
        response = Response()
        return add_cors_headers(response)
    
    return jsonify({
        "status": "healthy",
        "timestamp": time.time(),
        "service": "text-to-speech-api"
    })

@app.route('/api/languages', methods=['GET', 'OPTIONS'])
def supported_languages():
    """List supported languages"""
    if request.method == 'OPTIONS':
        response = Response()
        return add_cors_headers(response)
    
    languages = {
        "en": "English",
        "hi": "Hindi",
        "es": "Spanish",
        "fr": "French",
        "de": "German",
        "it": "Italian",
        "pt": "Portuguese",
        "ru": "Russian",
        "ja": "Japanese",
        "ko": "Korean",
        "zh-CN": "Chinese (Simplified)",
        "zh-TW": "Chinese (Traditional)",
        "ar": "Arabic",
        "bn": "Bengali",
        "gu": "Gujarati",
        "ta": "Tamil",
        "te": "Telugu",
        "ml": "Malayalam",
        "kn": "Kannada",
        "mr": "Marathi",
        "pa": "Punjabi"
    }
    
    return jsonify(languages)

@app.route('/api/tts', methods=['GET', 'POST', 'OPTIONS'])
def text_to_speech():
    """Text-to-speech endpoint"""
    if request.method == 'OPTIONS':
        response = Response()
        return add_cors_headers(response)
    
    try:
        # Get parameters
        if request.method == 'GET':
            text = request.args.get('text', '')
            lang = request.args.get('lang', 'en')
            slow = request.args.get('slow', 'false').lower() == 'true'
        else:  # POST
            if request.is_json:
                data = request.get_json()
                text = data.get('text', '')
                lang = data.get('lang', 'en')
                slow = data.get('slow', False)
            else:
                text = request.form.get('text', '')
                lang = request.form.get('lang', 'en')
                slow = request.form.get('slow', 'false').lower() == 'true'
        
        # Validate text
        if not text or len(text.strip()) == 0:
            return jsonify({
                "error": "No text provided",
                "usage": "Provide 'text' parameter",
                "example": "/api/tts?text=Hello%20World"
            }), 400
        
        # Limit text length for serverless
        text = text[:2000].strip()
        
        # Generate speech
        tts = gTTS(
            text=text,
            lang=lang,
            slow=slow,
            lang_check=False
        )
        
        # Create audio in memory
        audio_buffer = io.BytesIO()
        tts.write_to_fp(audio_buffer)
        audio_data = audio_buffer.getvalue()
        
        # Return audio response
        response = Response(
            audio_data,
            mimetype='audio/mpeg',
            headers={
                'Content-Disposition': 'inline; filename="speech.mp3"',
                'X-Text-Length': str(len(text)),
                'X-Language': lang,
                'Cache-Control': 'public, max-age=3600'
            }
        )
        
        return add_cors_headers(response)
        
    except Exception as e:
        error_message = str(e)
        return jsonify({
            "error": "Failed to generate speech",
            "message": error_message,
            "tip": "Make sure the language code is valid (e.g., 'en', 'hi', 'es')"
        }), 500

@app.route('/api/example', methods=['GET', 'OPTIONS'])
def example_endpoint():
    """Example endpoint with pre-defined text"""
    if request.method == 'OPTIONS':
        response = Response()
        return add_cors_headers(response)
    
    text = request.args.get('text', 'Hello, this is text to speech example.')
    lang = request.args.get('lang', 'en')
    
    try:
        tts = gTTS(text=text, lang=lang, slow=False)
        audio_buffer = io.BytesIO()
        tts.write_to_fp(audio_buffer)
        audio_data = audio_buffer.getvalue()
        
        response = Response(
            audio_data,
            mimetype='audio/mpeg',
            headers={
                'Content-Disposition': 'inline; filename="example.mp3"'
            }
        )
        
        return add_cors_headers(response)
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Vercel requires the app to be named 'app'
# This handler is for Vercel serverless
def handler(event, context):
    """Vercel serverless handler"""
    from flask import Flask, request as flask_request
    import json as json_module
    
    # Create a WSGI app for Vercel
    from werkzeug.wrappers import Request, Response as WerkzeugResponse
    
    # Parse the Vercel event
    path = event.get('path', '')
    http_method = event.get('httpMethod', 'GET')
    headers = event.get('headers', {})
    query_params = event.get('queryStringParameters', {})
    body = event.get('body', '')
    
    # Convert headers to dict
    environ = {
        'REQUEST_METHOD': http_method,
        'SCRIPT_NAME': '',
        'PATH_INFO': path,
        'QUERY_STRING': '',
        'SERVER_NAME': 'vercel',
        'SERVER_PORT': '443',
        'SERVER_PROTOCOL': 'HTTP/1.1',
        'wsgi.url_scheme': 'https',
        'wsgi.input': io.BytesIO(body.encode() if body else b''),
        'wsgi.errors': io.StringIO(),
        'wsgi.multithread': False,
        'wsgi.multiprocess': False,
        'wsgi.run_once': False,
    }
    
    # Add headers
    for key, value in headers.items():
        header_name = 'HTTP_' + key.upper().replace('-', '_')
        environ[header_name] = value
    
    # Create request
    with app.request_context(environ):
        try:
            # Process request
            response = app.full_dispatch_request()
            
            # Convert response to Vercel format
            return {
                'statusCode': response.status_code,
                'headers': dict(response.headers),
                'body': response.get_data(as_text=True) if response.mimetype == 'application/json' else response.get_data().decode('latin-1')
            }
        except Exception as e:
            return {
                'statusCode': 500,
                'headers': {'Content-Type': 'application/json'},
                'body': json_module.dumps({'error': str(e)})
            }

# For local development
if __name__ == '__main__':
    print("=" * 60)
    print("Text-to-Speech API")
    print("=" * 60)
    print("Running locally on http://localhost:5000")
    print("\nEndpoints:")
    print("  GET  /api/          - API information")
    print("  GET  /api/health    - Health check")
    print("  GET  /api/languages - Supported languages")
    print("  GET  /api/tts       - Text to speech")
    print("  GET  /api/example   - Example audio")
    print("\nExample URLs:")
    print("  http://localhost:5000/api/tts?text=Hello%20World")
    print("  http://localhost:5000/api/tts?text=नमस्ते&lang=hi")
    print("=" * 60)
    
    app.run(host='0.0.0.0', port=5000, debug=True)