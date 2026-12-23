import 'package:flutter/services.dart';
import 'package:flutter/widgets.dart';
import 'package:flutter_miuix/miuix.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hiana_app/data/api_client.dart';
import 'package:hiana_app/data/dict.dart';
import 'package:hiana_app/data/providers.dart';
import 'package:hiana_app/data/token_store.dart';
import 'package:hiana_app/data/vocab.dart';
import 'package:hiana_app/features/vocab/vocab_page.dart';

class _FakeApi extends ApiClient {
  _FakeApi() : super(TokenStore());
  final reviews = <String>[];

  static Map<String, dynamic> _item(String w) => {
    'word': w, 'note': null, 'context': 'a $w here', 'course': null, 'page': null,
    'status': 'new', 'ease': 2.5, 'intervalDays': 0, 'dueAt': 0, 'reps': 0, 'lapses': 0,
    'createdAt': 1, 'updatedAt': 1,
  };

  @override
  Future<List<dynamic>> sendList(String method, String path) async => [_item('alpha'), _item('beta')];

  @override
  Future<Map<String, dynamic>> send(String method, String path, {Object? body}) async {
    if (path.endsWith('/review')) {
      reviews.add('${path.split('/')[3]}:${(body as Map)['grade']}');
      return _item('x');
    }
    return {'total': 2, 'new': 2, 'learning': 0, 'known': 0, 'due': 2, 'today': 0};
  }
}

class _FakeDict extends DictService {
  @override
  Future<Lookup?> lookup(String word) async => Lookup(
    query: word,
    entry: DictEntry(w: word, t: '释义-$word'),
  );
}

void main() {
  testWidgets('复习：空格显示释义，数字键打分，到最后显示完成', (tester) async {
    final api = _FakeApi();
    await tester.pumpWidget(
      ProviderScope(
        overrides: [
          apiProvider.overrideWithValue(api),
          dictProvider.overrideWithValue(_FakeDict()),
          isGuestProvider.overrideWithValue(false),
        ],
        child: Directionality(
          textDirection: TextDirection.ltr,
          child: MediaQuery(
            data: const MediaQueryData(size: Size(800, 1200)),
            child: MiuixThemeController(
              colorSchemeMode: MiuixColorSchemeMode.light,
              lightColors: lightColorScheme(),
              darkColors: darkColorScheme(),
              textStyles: defaultTextStyles(),
              child: DefaultTextStyle(
                style: const TextStyle(fontSize: 14),
                child: ReviewTab(onGoLists: () {}),
              ),
            ),
          ),
        ),
      ),
    );
    await tester.pumpAndSettle();
    expect(find.text('1 / 2'), findsOneWidget);
    expect(find.text('显示释义（空格）'), findsOneWidget);

    await tester.sendKeyEvent(LogicalKeyboardKey.digit1); // 没翻面时数字键不算
    await tester.pump();
    expect(api.reviews, isEmpty);

    await tester.sendKeyEvent(LogicalKeyboardKey.space);
    await tester.pumpAndSettle();
    expect(find.text('释义-alpha'), findsOneWidget);

    await tester.sendKeyEvent(LogicalKeyboardKey.digit3);
    await tester.pumpAndSettle();
    expect(api.reviews, ['alpha:2']);
    expect(find.text('2 / 2'), findsOneWidget);

    await tester.sendKeyEvent(LogicalKeyboardKey.space);
    await tester.pumpAndSettle();
    await tester.sendKeyEvent(LogicalKeyboardKey.digit1);
    await tester.pumpAndSettle();
    expect(api.reviews, ['alpha:2', 'beta:0']);
    expect(find.text('复习完成'), findsOneWidget);
  });
}
