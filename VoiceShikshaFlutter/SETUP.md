# Flutter Development Environment Setup

## Prerequisites
- [Flutter SDK](https://docs.flutter.dev/get-started/install) (`>= 3.0.0`) on your `PATH`
- Android Studio / Android SDK (with `ANDROID_HOME` configured) for Android builds, or Google Chrome for web development

## Environment Setup

1. Ensure the `flutter` binary directory is added to your system `PATH`.
2. For Android development, configure `ANDROID_HOME` to point to your Android SDK directory and include `platform-tools`, `cmdline-tools/latest/bin`, and `emulator` in `PATH`.

## Verification Commands

After setup, verify your installation:

```bash
# Check Flutter installation
flutter doctor

# Check Flutter version
flutter --version

# Accept Android SDK licenses (if building for Android)
flutter doctor --android-licenses

# List available devices
flutter devices
```

## Project Setup

1. Navigate to the Flutter project:
   ```bash
   cd VoiceShikshaFlutter
   flutter pub get
   ```

2. Run the app (pointing to your local or remote Flask backend):
   ```bash
   flutter run --dart-define=API_BASE_URL=http://localhost:5000
   ```

## Troubleshooting

1. **Flutter not found**: Ensure `<path-to-flutter>/bin` is in your system `PATH`.
2. **Android SDK issues**: Verify `ANDROID_HOME` points to your installed Android SDK directory.
3. **License issues**: Run `flutter doctor --android-licenses` and accept the licenses.
4. **No devices**: Start an Android emulator, connect a physical device with USB debugging enabled, or pass `-d chrome`.
