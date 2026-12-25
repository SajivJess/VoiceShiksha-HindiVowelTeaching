from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from pitch import EnhancedPitchAnalyzer
import os
import uuid
from pydub import AudioSegment
import logging

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_PATH = os.environ.get("DATASET_PATH", os.path.join(BASE_DIR, "hindi_pitch_dataset.csv"))
DATA_DIR = os.environ.get("AUDIO_DATA_DIR", os.path.join(BASE_DIR, "data"))
UPLOAD_DIR = os.environ.get("UPLOAD_DIR", os.path.join(BASE_DIR, "uploads"))

allowed_origins_raw = os.environ.get("ALLOWED_ORIGINS", "*").strip()
allowed_origins = "*" if allowed_origins_raw == "*" else [
    origin.strip() for origin in allowed_origins_raw.split(",") if origin.strip()
]

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": allowed_origins}})

analyzer = EnhancedPitchAnalyzer(DATASET_PATH)

@app.route('/')
def home():
    return jsonify({
        "message": "Voice Shiksha API is running!",
        "status": "healthy",
        "endpoints": {
            "practice": "/practice",
            "analyze": "/analyze_pronunciation"
        }
    })

@app.route('/practice')
def practice():
    return jsonify({
        "message": "Voice practice endpoint - use Flutter app for UI",
        "status": "available",
        "instructions": "This is an API endpoint. Use the Flutter mobile app for the user interface."
    })

@app.route('/audio/<letter>')
def get_reference_audio(letter):
    """Serve reference audio files for the Listen button functionality"""
    try:
        # Map Hindi characters to English equivalents for file lookup
        hindi_to_english = {
            'अ': 'A',
            'आ': 'Aaa', 
            'इ': 'e',
            'ई': 'eee',
            'उ': 'u',
            'ऊ': 'Uuu',
            'ए': 'Ea',
            'ऐ': 'Eaa',
            'ओ': 'O',
            'औ': 'Oo',
            'अं': 'angg',
            'री': 'rii',
            'हहा': 'hahaa'
        }
        
        # Get the English equivalent for file lookup (sanitized against traversal)
        english_letter = os.path.basename(hindi_to_english.get(letter, letter))
        audio_file_path = os.path.join(DATA_DIR, f"{english_letter}.mpeg")
        
        if os.path.exists(audio_file_path):
            logger.info(f"🔊 Serving reference audio: {audio_file_path} for letter: {letter}")
            return send_file(audio_file_path, mimetype='audio/mpeg')
        else:
            logger.warning(f"❌ Reference audio not found: {audio_file_path}")
            return jsonify({
                "success": False,
                "message": f"Reference audio not available for '{letter}'"
            }), 404
            
    except Exception as e:
        logger.error(f"❌ Error serving reference audio: {str(e)}")
        return jsonify({
            "success": False,
            "message": f"Error loading audio: {str(e)}"
        }), 500

@app.route('/analyze_pronunciation', methods=['POST', 'OPTIONS'])
def analyze():
    # Handle CORS preflight requests
    if request.method == 'OPTIONS':
        return jsonify({'status': 'ok'})

    webm_path = None
    wav_path = None
    try:
        logger.info("📥 Received pronunciation analysis request")

        # Validate request
        if "audio" not in request.files or "target" not in request.form:
            logger.error("❌ Missing audio file or target parameter")
            return jsonify({
                "success": False,
                "message": "Missing audio file or target parameter"
            }), 400

        file = request.files["audio"]
        target = request.form["target"].strip()
        if not target:
            return jsonify({
                "success": False,
                "message": "Target parameter must not be empty"
            }), 400

        logger.info(f"🎯 Target letter: {target}")
        logger.info(f"📁 Audio file: {file.filename}")

        # Create uploads directory
        os.makedirs(UPLOAD_DIR, exist_ok=True)

        # Save uploaded file using a unique temporary prefix
        req_id = uuid.uuid4().hex
        src_ext = os.path.splitext(file.filename or "")[1].lower()
        webm_path = os.path.join(UPLOAD_DIR, f"{req_id}{src_ext or '.webm'}")
        wav_path = os.path.join(UPLOAD_DIR, f"{req_id}.wav")
        file.save(webm_path)

        # Get actual file size after saving
        actual_file_size = os.path.getsize(webm_path)
        logger.info(f"💾 Saved audio file to: {webm_path}, Actual size: {actual_file_size} bytes")

        # Use uploaded WAV directly when valid RIFF/WAVE; otherwise convert via pydub/FFmpeg
        with open(webm_path, "rb") as f:
            header = f.read(12)
        is_wav = len(header) >= 12 and header[:4] == b"RIFF" and header[8:12] == b"WAVE"

        if is_wav:
            if webm_path != wav_path:
                os.replace(webm_path, wav_path)
            logger.info(f"✅ Using uploaded WAV audio directly: {wav_path}")
        else:
            try:
                audio = AudioSegment.from_file(webm_path)
                audio.export(wav_path, format="wav")
                logger.info(f"🔄 Converted audio to: {wav_path}")
            except Exception as e:
                logger.error(f"❌ Audio conversion failed: {e}")
                return jsonify({
                    "success": False,
                    "message": f"Audio conversion failed (ensure FFmpeg is installed for non-WAV formats): {str(e)}"
                }), 500

        # Analyze pronunciation
        logger.info("🔍 Starting pronunciation analysis...")
        results = analyzer.analyze_pronunciation(target, audio_path=wav_path)

        if results and isinstance(results, dict):
            analysis_ok = bool(results.get("success", False))
            logger.info("✅ Analysis completed" if analysis_ok else f"⚠️ Analysis returned failure: {results.get('error')}")
            payload = {
                "success": analysis_ok,
                "feedback": results['feedback'].get('overall', ''),
                "score": results['feedback'].get('composite_score', 0),
                "level": results['feedback'].get('level', 'Error'),
                "detailed_feedback": {
                    "pitch_level": results['feedback'].get('pitch_level', ''),
                    "stability": results['feedback'].get('stability', ''),
                    "similarities": results.get('similarities', {}),
                    "voice_characteristics": results.get('features', results.get('voice_characteristics', {}))
                }
            }
            if not analysis_ok and results.get("error"):
                payload["message"] = results["error"]
            return jsonify(payload)
        else:
            logger.error("❌ Analysis returned no results")
            return jsonify({
                "success": False,
                "message": "Analysis failed - no results returned"
            }), 500

    except Exception as e:
        logger.error(f"❌ Unexpected error during analysis: {str(e)}")
        return jsonify({
            "success": False,
            "message": f"Server error: {str(e)}"
        }), 500
    finally:
        for temp_path in (webm_path, wav_path):
            if temp_path and os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except OSError:
                    pass

if __name__ == '__main__':
    host = os.environ.get('HOST', '0.0.0.0')
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', 'false').lower() == 'true'
    logger.info("🚀 Starting Voice Shiksha Flask server...")
    logger.info(f"📍 Server will be available at: http://{host}:{port}")
    logger.info("🔗 Flutter app should connect to this URL")
    app.run(debug=debug, host=host, port=port)
