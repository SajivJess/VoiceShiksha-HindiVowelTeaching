import 'package:flutter_test/flutter_test.dart';
import 'package:voice_shiksha_flutter/main.dart';

void main() {
  testWidgets('VoiceShikshaApp renders home screen branding and activities', (WidgetTester tester) async {
    await tester.pumpWidget(const VoiceShikshaApp());
    await tester.pump();

    expect(find.text('Voice Shiksha'), findsOneWidget);
    expect(find.text('Speak & Learn'), findsOneWidget);
  });
}
