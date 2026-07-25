import 'package:flutter_test/flutter_test.dart';
import 'package:alert360/main.dart';

void main() {
  testWidgets('App renders without crashing', (WidgetTester tester) async {
    await tester.pumpWidget(const Alert360App());
    await tester.pump();
    expect(find.byType(Alert360App), findsOneWidget);
  });
}
