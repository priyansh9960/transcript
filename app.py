import os
import uuid
import time
import threading
from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
import whisper
from werkzeug.utils import secure_filename

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = 'uploads'
TRANSCRIPTS_FOLDER = 'transcripts'
ALLOWED_EXTENSIONS = {'mp3', 'wav', 'm4a', 'ogg', 'webm', 'flac', 'aac'}
MAX_FILE_SIZE = 500 * 1024 * 1024  # 500MB

# Create directories if they don't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(TRANSCRIPTS_FOLDER, exist_ok=True)

# Global variables for progress tracking
processing_jobs = {}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def process_audio_background(file_path, model_name, job_id):
    """Process audio file in background thread"""
    try:
        # Load Whisper model
        model = whisper.load_model(model_name)

        # Update status
        processing_jobs[job_id]['status'] = 'processing'

        # Transcribe with specific language for Hindi/Marathi/Gujarati
        result = model.transcribe(
            file_path,
            language='hi',  # Default to Hindi, you can modify based on selection
            task="translate",  # Force translation to English
            verbose=False,
        )

        # Save transcript
        transcript_filename = f"{job_id}.txt"
        transcript_path = os.path.join(TRANSCRIPTS_FOLDER, transcript_filename)

        with open(transcript_path, 'w', encoding='utf-8') as f:
            f.write(result['text'].strip())

        # Update status with results
        processing_jobs[job_id].update({
            'status': 'completed',
            'text': result['text'].strip(),
            'download_url': f'/download/{transcript_filename}',
            'model_used': model_name
        })

        # Clean up original file
        try:
            os.remove(file_path)
        except:
            pass

    except Exception as e:
        # Update status with error
        processing_jobs[job_id].update({
            'status': 'error',
            'error': str(e)
        })

        # Clean up on error
        try:
            os.remove(file_path)
        except:
            pass

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    if not allowed_file(file.filename):
        return jsonify({'error': 'File type not allowed'}), 400

    # Get model preference
    model_name = request.form.get('model', 'tiny.en')
    quality = request.form.get('quality', 'fast')

    # Adjust model based on quality preference
    if quality == 'high':
        model_name = 'medium' if model_name in ['tiny', 'base'] else model_name
    else:
        model_name = 'tiny' if model_name in ['small', 'medium', 'large'] else model_name

    filename = secure_filename(file.filename)
    file_path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(file_path)

    # Generate unique job ID
    job_id = str(uuid.uuid4())

    # Initialize job status
    processing_jobs[job_id] = {
        'status': 'queued',
        'file_path': file_path,
        'model_name': model_name
    }

    # Start processing in background thread
    thread = threading.Thread(target=process_audio_background,
                            args=(file_path, model_name, job_id))
    thread.daemon = True
    thread.start()

    return jsonify({
        'job_id': job_id,
        'message': 'Processing started',
        'status': 'queued'
    })

@app.route('/status/<job_id>')
def get_status(job_id):
    if job_id in processing_jobs:
        return jsonify(processing_jobs[job_id])
    return jsonify({'error': 'Job not found'}), 404

@app.route('/download/<filename>')
def download_file(filename):
    return send_from_directory(TRANSCRIPTS_FOLDER, filename, as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
