 # Audio to Text Transcriber

A web application that transcribes audio files to English text using OpenAI's Whisper model. Supports multiple audio formats and languages.

## Features

- Upload audio files in various formats (MP3, WAV, M4A, OGG, WEBM)
- Automatic language detection and translation to English
- Clean, responsive user interface
- Drag and drop file upload
- Copy transcribed text to clipboard
- File size limit: 50MB
- Select Whisper model (tiny/base/small/medium)
- Downloads transcript as .txt after processing

## Prerequisites

- Python 3.8 or higher
- FFmpeg (required by Whisper)
- pip (Python package manager)

## Installation

1. Clone this repository or download the source code
2. Install FFmpeg:
   - Windows: Download from https://ffmpeg.org/download.html and add to PATH
   - macOS: `brew install ffmpeg`
   - Ubuntu/Debian: `sudo apt update && sudo apt install ffmpeg`

3. Create and activate a virtual environment (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: .\venv\Scripts\activate
   ```

4. Install the required Python packages:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. Start the Flask development server:
   ```bash
   python app.py
   ```

2. Open your web browser and navigate to:
   ```
   http://localhost:5000
   ```

3. Drag and drop an audio file or click to select one
4. Choose a Whisper model (default: base)
5. Wait for the transcription to complete
6. Copy the transcribed text to your clipboard or click "Download .txt"

## Docker (optional)

You can run this app in Docker (FFmpeg is included in the image):

1. Build the image:
   ```bash
   docker build -t transcript-app .
   ```

2. Run the container:
   ```bash
   docker run --rm -p 5000:5000 --name transcript transcript-app
   ```

3. Open http://localhost:5000 in your browser.

## Notes

- The first time you run the application, it will download the Whisper model (approximately 1GB)
- Processing time depends on the length of the audio file and your computer's performance
- For production use, consider using a more powerful Whisper model (e.g., "small" or "medium") for better accuracy
- For production, you can serve via `waitress` (already configured in Dockerfile) or any WSGI server

## License

This project is open source and available under the MIT License.
