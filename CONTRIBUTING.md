# Contributing to VoiceShiksha

Thank you for your interest in contributing to **VoiceShiksha**!

## Development Setup

1. Fork and clone the repository:
   ```bash
   git clone https://github.com/SajivJess/VoiceShiksha.git
   cd VoiceShiksha
   ```
2. Set up a Python 3.11 virtual environment and install backend dependencies (ensure **FFmpeg** is also installed on your system PATH):
   ```bash
   python -m venv .venv
   # Windows PowerShell: .venv\Scripts\Activate.ps1
   # macOS/Linux: source .venv/bin/activate
   pip install -r requirements.txt
   cp .env.example .env
   ```
3. Set up the Flutter frontend:
   ```bash
   cd VoiceShikshaFlutter
   flutter pub get
   ```

## Running Checks

Before submitting a pull request, please verify both backend and frontend:

- **Backend syntax & route checks**:
  ```bash
  python -m compileall app.py pitch.py audiopitch.py test_deployment.py
  python test_deployment.py http://localhost:5000
  ```
- **Flutter analysis & widget tests**:
  ```bash
  cd VoiceShikshaFlutter
  flutter analyze
  flutter test
  ```

## Contribution Guidelines

- Keep pull requests focused and concise.
- Never commit `.env` files, personal device/LAN IPs, user audio uploads, or model/keystore binaries.
- Document any new environment variables in `.env.example` and `README.md`.
- Update or add tests for any behavioral changes.

## License

By contributing, you agree that your contributions will be licensed under the MIT License (see [LICENSE](LICENSE)).
