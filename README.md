# VoiceShiksha

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.11](https://img.shields.io/badge/Python-3.11-3776AB?style=flat&logo=python&logoColor=white)](runtime.txt)
[![Flutter 3.x](https://img.shields.io/badge/Flutter-3.x-02569B?style=flat&logo=flutter&logoColor=white)](VoiceShikshaFlutter/pubspec.yaml)

**VoiceShiksha** is a multi-modal speech practice platform designed to help young children and hearing- or speech-impaired learners practice Hindi vowel pronunciation through child-friendly mobile/web exercises and real-time acoustic pitch & waveform feedback.

---

## 🎯 Purpose & What Problem Does It Solve?

Children with speech delays, articulation challenges, or limited access to specialized speech therapists often lack immediate, non-judgmental feedback when learning foundational vowel sounds. Generic speech-to-text tools primarily transcribe whole sentences and frequently fail on isolated vowel sounds or child vocal ranges.

**VoiceShiksha** solves this by:
- **Comparing acoustic pitch contours directly** instead of relying solely on commercial transcription APIs.
- **Providing structured, bite-sized vowel drills** (`अ`, `आ`, `इ`, `ई`, `उ`, `ऊ`, `ए`, `ऐ`, `ओ`, `औ`, `अं`, `री`, `हहा`) with reference audio playback and intuitive pronunciation hints.
- **Delivering instant numerical & plain-language feedback** (composite accuracy score, pitch level guidance, and vocal stability hints) inside a playful Flutter interface.

---

## ✨ Innovation & Key Highlights

- **4-Metric Weighted Acoustic Similarity (`pitch.py` — `EnhancedPitchAnalyzer`)**:
  - Signal preprocessing with pre-emphasis filtering, normalization, and Butterworth low-pass filtering (`16 kHz` mono).
  - Pitch extraction via `librosa.piptrack` with YIN fundamental frequency (`f0`) fallback (`80–1000 Hz`).
  - Weighted composite score (`0–100`) combining **DTW Contour Similarity** (`fastdtw`), **Statistical Feature Similarity** (`mean_pitch`, `std_pitch`, `pitch_range`, `jitter`, `shimmer`), **Pitch Correlation**, and **Normalized RMSE Similarity**.
- **Reference Audio Streaming & Pronunciation Comparison**: Serves reference vowel recordings directly from `/audio/<letter>` while comparing incoming browser/mobile recordings against `hindi_pitch_dataset.csv`.
- **Portable Configuration (`ApiConfig` + `.env`)**: Inject backend endpoints cleanly at Flutter build/run time with `--dart-define=API_BASE_URL=...`, and configure Flask paths/CORS via `.env`.

---

## 🚀 Features

### Backend (Flask + Librosa)
- `GET /` — API health check and available endpoints
- `GET /practice` — Practice API status endpoint
- `GET /audio/<letter>` — Streams reference `.mpeg` audio for Hindi vowels or English keys
- `POST /analyze_pronunciation` — Accepts uploaded `audio` + `target` vowel, converts audio to WAV via `pydub`/FFmpeg, analyzes pitch contours, cleans up temporary files automatically, and returns score, level, and detailed feedback
- **Research & Dataset Scripts**: `audiopitch.py` (classical ML classifier comparison across extracted features) and `pronouns.py` (experimental Whisper transcription script)

### Frontend (`VoiceShikshaFlutter/`)
- **Home Hub** (`home_screen.dart`): Kid-friendly navigation across activities
- **Speak & Learn** (`speak_screen.dart`): Record voice, listen to reference audio, and view live pronunciation analysis
- **Learn Letters** (`learn_screen.dart`): Interactive Hindi vowel cards with phonetic hints (`letter.dart`)
- **Analysis Dashboard, Progress, Games & Songs** (`analysis_dashboard_screen.dart`, `simple_progress_screen.dart`, `games_screen.dart`, `songs_screen.dart`)

---

## 🛠️ Tech Stack

| Layer | Technology |
| --- | --- |
| **Backend API** | Python 3.11, Flask, Flask-CORS, Gunicorn, python-dotenv |
| **Audio & DSP** | Librosa, FastDTW, SciPy, NumPy, Pandas, Pydub + FFmpeg, soundfile |
| **Frontend App** | Flutter (Dart `>=3.0.0 <4.0.0`), Dio, AudioPlayers, Record, Flutter TTS, Lottie |
| **Deployment Ready** | `Procfile` (`gunicorn app:app`) + `runtime.txt` |

---

## 📋 Prerequisites & Step-by-Step Installation

### Prerequisites
- **Python 3.11** (see `runtime.txt`)
- **FFmpeg** installed and available on your system `PATH` (required by `pydub` for WebM/MPEG/WAV decoding)
- **Flutter SDK 3.0+** (and Chrome for web, or Android SDK for mobile)

### 1. Clone the Repository
```bash
git clone https://github.com/SajivJess/VoiceShiksha.git
cd VoiceShiksha
```

### 2. Set Up & Run the Python Backend
```bash
# Create and activate a virtual environment
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env

# Start the Flask server
python app.py
```
The API listens on `http://0.0.0.0:5000` by default (`http://localhost:5000` locally).

You can verify the running server with:
```bash
python test_deployment.py http://localhost:5000
```

### 3. Set Up & Run the Flutter App
Open a new terminal while the Flask backend is running:
```bash
cd VoiceShikshaFlutter
flutter pub get

# Run on Chrome / Web or Desktop (uses default http://localhost:5000)
flutter run -d chrome

# Or point explicitly to a custom/remote backend or Android emulator host:
flutter run --dart-define=API_BASE_URL=http://10.0.2.2:5000
```

---

## 🧭 Step-by-Step How to Use

1. **Launch the Backend**: Start `python app.py` and confirm `http://localhost:5000/` returns `{"status": "healthy", ...}`.
2. **Open VoiceShiksha in Flutter**: Launch the Flutter app on Chrome, desktop, or an Android device/emulator with microphone permissions enabled.
3. **Explore Hindi Vowels (`Learn`)**: Open the **Learn** screen to browse Hindi vowels (`अ` through `औ`) and read English pronunciation cues.
4. **Listen & Practice (`Speak & Learn`)**:
   - Select a target vowel.
   - Tap **Listen** to play the reference pronunciation fetched from `/audio/<letter>`.
   - Tap **Record**, pronounce the sound clearly for ~2 seconds, and stop recording.
5. **Review Instant Feedback**: View your overall score (`0–100`), level (`Excellent`, `Good`, `Moderate`, or `Needs Improvement`), pitch level tips (too high/low/appropriate), and vocal stability feedback.
6. **Track & Explore**: Open the **Progress** or **Analysis Dashboard** screens to check server connectivity and practice summaries.

---

## ⚙️ Environment Variables

Create a `.env` file from `.env.example` for backend configuration:

| Variable | Default | Description |
| --- | --- | --- |
| `HOST` | `0.0.0.0` | Interface the Flask server binds to |
| `PORT` | `5000` | Port for the Flask server |
| `FLASK_DEBUG` | `false` | Enable Flask debug mode (`true`/`false`) |
| `ALLOWED_ORIGINS` | `*` | Comma-separated CORS origins (or `*`) |
| `DATASET_PATH` | `hindi_pitch_dataset.csv` | Path to reference pitch summary CSV |
| `AUDIO_DATA_DIR` | `data` | Directory containing reference `.mpeg` vowel files |
| `UPLOAD_DIR` | `uploads` | Temporary workspace for incoming audio conversions (auto-cleaned per request) |

Flutter runtime URL override:
```bash
flutter run --dart-define=API_BASE_URL=https://your-backend.example.com
```

---

## 📁 Project Structure

```text
VoiceShiksha/
├── app.py                          # Flask API server (/ , /practice, /audio/<letter>, /analyze_pronunciation)
├── pitch.py                        # EnhancedPitchAnalyzer (4-metric DTW/feature/correlation/RMSE scoring)
├── audiopitch.py                   # Offline feature/model training comparison script
├── pronouns.py                     # Experimental Whisper-based pronunciation script
├── test_deployment.py              # CLI health and audio endpoint verification script
├── hindi_pitch_dataset.csv         # Reference Hindi vowel pitch & duration table
├── data/                           # Reference .mpeg vowel audio recordings
├── uploads/                        # Temporary upload staging directory (.gitkeep tracked)
├── requirements.txt                # Python dependencies
├── Procfile & runtime.txt          # Gunicorn / Python 3.11 deployment config
├── .env.example                    # Environment variable template
├── DEPLOYMENT_GUIDE.md             # Cloud deployment instructions (Railway, Render, Heroku)
├── BACKEND_INTEGRATION_ROADMAP.md  # Planned feature roadmap
├── CONTRIBUTING.md                 # Contribution guidelines
├── LICENSE                         # MIT License
└── VoiceShikshaFlutter/            # Flutter client application
    ├── lib/
    │   ├── main.dart               # App entry point (VoiceShikshaApp)
    │   ├── config/api_config.dart  # Build-time API_BASE_URL configuration
    │   ├── models/                 # Letter & AnalysisResult data models
    │   ├── screens/                # Home, Speak, Learn, Games, Songs, Progress & Dashboard
    │   ├── services/               # AudioService, PronunciationAnalysisService, TTS service
    │   └── widgets/                # Custom buttons, cards, and feedback components
    ├── assets/                     # Bundled audio & image assets
    ├── test/widget_test.dart       # Flutter widget smoke test
    └── pubspec.yaml                # Flutter package manifest
```

---

## 🤝 Contributing & 📄 License

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

This project is licensed under the **MIT License** — see [LICENSE](LICENSE) for details.
