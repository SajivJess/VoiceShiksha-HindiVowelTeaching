class ApiConfig {
  /// Backend base URL injected at build/run time via:
  ///   `flutter run --dart-define=API_BASE_URL=http://<host>:5000`
  /// Defaults to `http://localhost:5000` for local desktop/web development
  /// (use `http://10.0.2.2:5000` when targeting the Android emulator).
  static const String baseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'http://localhost:5000',
  );

  /// Returns true when communicating over HTTPS.
  static bool get isCloudDeployment => baseUrl.startsWith('https://');

  /// Human-readable environment label derived from [baseUrl].
  static String get environmentName => isCloudDeployment ? 'Cloud' : 'Local';
}
