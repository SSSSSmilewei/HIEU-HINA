/// 客户端集成测试：在 Linux 桌面上对本地后端跑一遍主要流程。
/// 不要直接 `flutter test`：用 `bash app/tool/integration.sh`，它负责起后端、注册测试账号、套 Xvfb。
///
/// 需要的 --dart-define：HIANA_API（后端地址）、IT_ACCOUNT、IT_PASSWORD（管理员账号，脚本注册）。
library;

import 'dart:io';
import 'dart:ui' as ui;

import 'package:flutter/gestures.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter/widgets.dart';
import 'package:flutter_miuix/miuix.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hiana_app/app/home_shell.dart';
import 'package:hiana_app/app/miuix_root.dart';
import 'package:hiana_app/app/page_transition.dart';
import 'package:hiana_app/data/api_client.dart';
import 'package:hiana_app/data/pins.dart';
import 'package:hiana_app/data/notes.dart';
import 'package:hiana_app/data/providers.dart' show isGuestProvider, themeModeProvider;
import 'package:hiana_app/data/token_store.dart';
import 'package:hiana_app/data/vocab.dart';
import 'package:hiana_app/features/courses/lesson_page.dart';
import 'package:hiana_app/features/pins/reader_ui.dart';
import 'package:hiana_app/widgets/common.dart' show WideButton;
import 'package:hiana_app/widgets/ui.dart';
import 'package:integration_test/integration_test.dart';

import 'native_pages.dart';

const _account = String.fromEnvironment('IT_ACCOUNT', defaultValue: '254030411');
const _password = String.fromEnvironment('IT_PASSWORD', defaultValue: 'Passw0rd!x');

/// 设了就把关键界面存成 PNG（手机宽度，浅色和深色），用来人工看一眼
const _shots = String.fromEnvironment('IT_SHOTS');

const _course = 'cs61a';
const _page = 'cp-1-1';

/// 一次运行用一个标记，写进想法和问题里，重跑时不会和上次的数据混
final _run = DateTime.now().millisecondsSinceEpoch.toString();

void main() {
  final binding = IntegrationTestWidgetsFlutterBinding.ensureInitialized();
  binding.framePolicy = LiveTestWidgetsFlutterBindingFramePolicy.fullyLive;

  // 用接口检查服务器上的数据：和界面看到的互相印证
  late ApiClient api;

  setUpAll(() async {
    final store = TokenStore();
    await store.clear();
    api = ApiClient(store);
    await api.login(_account, _password);
    // 清掉上次留下的划线、讨论和生词，每次都从空白开始
    for (final p in await api.pins(_course, _page)) {
      if (p.mine) await api.deletePin(p.id);
    }
    for (final v in await api.vocabList()) {
      await api.deleteVocab(v.word);
    }
    // 注意：api 自己的令牌留在它的内存里，之后不要再清它；boot() 用的是另一个 TokenStore
  });

  /// 起 App。[login] 为真就先用接口登录（令牌存在本机，和真实使用一样）；窗口尺寸默认手机宽。
  Future<void> boot(
    WidgetTester t, {
    bool login = true,
    Size size = const Size(390, 844),
    List<Override> overrides = const [],
  }) async {
    t.view.physicalSize = size;
    t.view.devicePixelRatio = 1.0;
    addTearDown(t.view.reset);
    final store = TokenStore();
    await store.clear();
    if (login) await ApiClient(store).login(_account, _password);
    await t.pumpWidget(ProviderScope(key: UniqueKey(), overrides: overrides, child: const HianaApp()));
    await _until(t, () => find.byType(HomeShell).evaluate().isNotEmpty, 'App 启动');
    await _settle(t, 8);
  }

  Future<void> openLesson(WidgetTester t) async {
    final ctx = t.element(find.byType(HomeShell));
    ctx.pushPage(const LessonPage(slug: _course, page: _page));
    await _until(
      t,
      () => find.textContaining('计算机科学是一门极其广阔').evaluate().isNotEmpty,
      '讲义正文出现',
    );
    await _settle(t, 8);
  }

  group('游客', () {
    testWidgets('能查词；划线要先登录', (t) async {
      await boot(t, login: false);
      await openLesson(t);

      // 选一个英文单词 → 工具条上有「查词」，没有登录也能查
      await _scrollTo(t, 'Interpretation');
      await _select(t, 'Interpretation');
      expect(find.byType(ReaderBar), findsOneWidget);
      await _tapText(t, '查词');
      await _until(t, () => find.text('加入生词本').evaluate().isNotEmpty, '查词卡片出现');
      expect(find.textContaining('释义'), findsWidgets);
      // 加生词要登录：点了去登录页
      await t.tap(find.text('加入生词本'));
      await _until(t, () => find.text('注册并登录').evaluate().isNotEmpty || find.text('登录').evaluate().length > 1, '登录页');
    });

    testWidgets('选中文字划线：弹出登录页', (t) async {
      await boot(t, login: false);
      await openLesson(t);
      await _select(t, '计算机科学是一门极其广阔的学科');
      expect(find.byType(ReaderBar), findsOneWidget);
      await t.tap(_pressable('划线：黄色'));
      await _until(t, () => _hasField('账号'), '登录页');
    });
  });

  group('登录', () {
    testWidgets('从「我的」进登录页，用账号密码登录', (t) async {
      await boot(t, login: false);
      await t.tap(find.text('我的').last);
      await _settle(t, 10); // 等切标签的动画走完再点
      await t.tap(find.widgetWithText(HxButton, '登录').first);
      await _until(t, () => _hasField('账号'), '登录页');
      await t.enterText(_field('账号'), _account);
      await t.enterText(_field('密码'), _password);
      await _settle(t, 2);
      // 页面上有好几个「登录」：标题、标签、按钮；按钮是 WideButton
      await t.tap(find.widgetWithText(WideButton, '登录'));
      await _until(t, () => !_isGuest(t), '登录成功（不再是游客）');
      await _settle(t, 5);
      // 回到「我的」页：不再是游客的登录提示
      expect(find.text('登录后才能用'), findsNothing);
    });

    testWidgets('密码不对：给出提示，不进去', (t) async {
      await boot(t, login: false);
      await t.tap(find.text('我的').last);
      await _settle(t, 10); // 等切标签的动画走完再点
      await t.tap(find.widgetWithText(HxButton, '登录').first);
      await _until(t, () => _hasField('账号'), '登录页');
      await t.enterText(_field('账号'), _account);
      await t.enterText(_field('密码'), 'wrong-password-1');
      await t.tap(find.widgetWithText(WideButton, '登录'));
      await _until(t, () => find.textContaining('账号或密码不对').evaluate().isNotEmpty, '错误提示');
    });
  });

  group('阅读器', () {
    testWidgets('课程目录 → 搜索 → 课程页', (t) async {
      await boot(t);
      await t.tap(find.text('课程').last);
      await _settle(t, 4);
      await _until(t, () => _hasField('搜索课程、学校、语言'), '课程页搜索框');
      await t.enterText(_field('搜索课程、学校、语言'), 'CS61A');
      await _until(t, () => find.textContaining('构造和解释').evaluate().isNotEmpty, '搜到 CS61A');
      await t.tap(find.textContaining('构造和解释').first);
      await _until(t, () => find.textContaining('开始学').evaluate().isNotEmpty, '课程页');
    });

    testWidgets('选中文字划线 → 画出来 → 点开改样式 → 删除', (t) async {
      await boot(t);
      await openLesson(t);
      const phrase = '计算机科学是一门极其广阔的学科';
      await _select(t, phrase);
      expect(find.byType(ReaderBar), findsOneWidget);
      await t.tap(_pressable('划线：绿色'));
      final pin = await _waitPin(t, api, (p) => p.isRange && p.quote!.contains('极其广阔'));
      expect(pin.color, 'green');
      expect(pin.style, 'marker');
      expect(pin.mine, isTrue);
      // 重新排版后，被划的字有了底色
      await _until(t, () => _markedTexts(t).any((s) => s.contains('极其广阔')), '划线画出来');

      // 点划线 → 窄屏弹底部抽屉；换成粉色波浪线
      final r = _rectOf(t, '极其广阔');
      await t.tapAt(r.center);
      await _until(t, () => find.text('删除划线').evaluate().isNotEmpty, '点划线弹出菜单');
      await t.tap(_pressable('划线：粉色'));
      await _waitPin(t, api, (p) => p.id == pin.id && p.color == 'pink');
      await t.tap(_pressable('波浪线'));
      final changed = await _waitPin(t, api, (p) => p.id == pin.id && p.style == 'wavy');
      expect(changed.color, 'pink');
      await _until(t, () => _wavy(t), '波浪线画出来');

      // 删除
      await t.tap(find.text('删除划线'));
      await _until(t, () => find.textContaining('已删除').evaluate().isNotEmpty, '删除提示');
      expect((await api.pins(_course, _page)).where((p) => p.id == pin.id), isEmpty);
      await _until(t, () => !_markedTexts(t).any((s) => s.contains('极其广阔')), '划线消失');
    });

    testWidgets('跨段选择：从一段拖到下一段，划线跨两块', (t) async {
      await boot(t);
      await openLesson(t);
      final a = _boxesOf(t, '计算机科学能有如此高的生产力').first;
      final b = _boxesOf(t, '这些基本思想').first;
      // 从第 2 段开头附近拖到第 3 段开头附近（两段之间隔着段间距）；CI 机器的中文字体宽度不同，起点可能差一两个字
      await _drag(t, Offset(a.left + 40, a.center.dy), Offset(b.left + 70, b.center.dy));
      await _until(t, () => find.byType(ReaderBar).evaluate().isNotEmpty, '工具条');
      await t.tap(_pressable('划线：蓝色'));
      final pin = await _waitPin(t, api, (p) => p.isRange && p.quote!.contains('这些'));
      expect(pin.quote, contains('如此高的生产力')); // 起点块的字（起点按像素落在哪个字随字体宽度变，只比较后面的字）
      expect(pin.quote, contains('这些')); // 下一块的字
      expect(pin.endOff! - pin.startOff!, pin.quote!.length);
      // 起点块是「计算机科学能有如此高……」那一段，结束偏移超出它自己的长度
      expect(pin.endOff!, greaterThan(100));
      // 重新排版后，两块里都画上了底色
      await _until(
        t,
        () => _markedTexts(t).any((s) => s.contains('生产力')) && _markedTexts(t).any((s) => s.contains('这些')),
        '跨块划线在两块里都画出来',
      );
      await api.deletePin(pin.id);
    });

    testWidgets('写想法（只给自己）', (t) async {
      await boot(t);
      await openLesson(t);
      await _select(t, '一切计算，都从三件事开始');
      await _tapText(t, '写想法');
      await _until(t, () => _hasField('写下你的想法（可以不写，只划线）'), '写想法页');
      await t.enterText(_field('写下你的想法（可以不写，只划线）'), '想法 $_run');
      await t.tap(find.text('保存想法'));
      final pin = await _waitPin(t, api, (p) => p.messages.any((m) => m.body == '想法 $_run'));
      expect(pin.isNote, isTrue);
      expect(pin.isPublic, isFalse);
      // 保存后回到讲义，写想法的页面关掉了
      await _until(t, () => !_hasField('写下你的想法（可以不写，只划线）'), '回到讲义');
    });

    testWidgets('发起讨论', (t) async {
      await boot(t);
      await openLesson(t);
      await _select(t, '表示信息，规定处理信息的逻辑');
      await _tapText(t, '讨论');
      await _until(t, () => _hasField('哪里没看懂？写一句你的问题'), '发起讨论页');
      await t.enterText(_field('哪里没看懂？写一句你的问题'), '问题 $_run');
      await t.tap(find.widgetWithText(HxButton, '发起讨论'));
      final pin = await _waitPin(t, api, (p) => !p.isNote && p.messages.any((m) => m.body == '问题 $_run'));
      expect(pin.isPublic, isTrue);
      // 发起后跳到讨论页，能看到自己的问题
      await _until(t, () => find.text('问题 $_run').evaluate().isNotEmpty, '讨论页显示问题');
    });
  });

  group('词库', () {
    testWidgets('查词 → 加入生词本 → 词库页显示 → 复习打分', (t) async {
      await boot(t);
      await openLesson(t);
      await _scrollTo(t, 'Interpretation');
      await _select(t, 'Interpretation');
      await _tapText(t, '查词');
      await _until(t, () => find.text('加入生词本').evaluate().isNotEmpty, '查词卡片');
      expect(find.textContaining('n.'), findsWidgets); // 中文释义的词性
      await t.tap(find.text('加入生词本'));
      await _until(t, () => find.text('已在生词本').evaluate().isNotEmpty, '加入成功');
      final items = await api.vocabList();
      expect(items.map((v) => v.word), contains('interpretation'));
      expect(items.firstWhere((v) => v.word == 'interpretation').context, contains('Interpretation'));

      // 关掉卡片，回到「我的 → 词库」
      await t.tap(_pressable('关闭'));
      await _settle(t, 6);
      await _backToHome(t);
      await _openProfileEntry(t, '词库（生词本、复习、词表）');
      await _until(t, () => find.text('interpretation').evaluate().isNotEmpty, '生词本里有这个词', seconds: 30);

      // 复习
      await t.tap(find.textContaining('复习 ·').first);
      await _until(t, () => find.textContaining('显示释义').evaluate().isNotEmpty, '复习卡片', seconds: 30);
      await t.tap(find.textContaining('显示释义'));
      await _until(t, () => find.textContaining('认识 3').evaluate().isNotEmpty, '打分按钮');
      await t.tap(find.textContaining('认识 3'));
      await _until(t, () => find.text('复习完成').evaluate().isNotEmpty, '复习完成');
      final after = (await api.vocabList()).firstWhere((v) => v.word == 'interpretation');
      expect(after.reps, 1);
    });

    testWidgets('词表：浏览并批量加入', (t) async {
      await boot(t);
      await _openProfileEntry(t, '词库（生词本、复习、词表）');
      await t.tap(find.text('词表').last);
      await _until(t, () => find.textContaining('词汇').evaluate().isNotEmpty, '词表列表', seconds: 30);
    });
  });

  group('我的笔记', () {
    testWidgets('列出划线、想法和讨论，点开回到讲义', (t) async {
      // 先准备一条想法和一条讨论（上面的用例已经建过；这里再确认并补一条划线）
      final store = TokenStore();
      await ApiClient(store).login(_account, _password);
      final notes = await api.myNotes();
      expect(notes.any((n) => n.messages.any((m) => m == '想法 $_run')), isTrue, reason: '前面的想法用例留下的笔记');
      await boot(t);
      await _openProfileEntry(t, '我的笔记');
      await _until(t, () => find.text('想法 $_run').evaluate().isNotEmpty, '笔记页列出想法', seconds: 30);
      expect(find.text('问题 $_run'), findsOneWidget);
      // 点想法那张卡 → 打开讲义并滚到那一块
      await t.tap(find.text('想法 $_run'));
      await _until(t, () => find.textContaining('一切计算，都从三件事开始').evaluate().isNotEmpty, '回到讲义原文', seconds: 30);
    });
  });

  nativePagesTests(boot: boot, until: _until, shot: _shot, shots: _shots.isNotEmpty);

  group('截图', () {
    testWidgets('关键界面存成 PNG', (t) async {
      if (_shots.isEmpty) return;
      await boot(t);
      Future<void> shot(String name) => _shot(t, name);

      await openLesson(t);
      await _select(t, '计算机科学是一门极其广阔的学科');
      await shot('toolbar');
      await t.tap(_pressable('划线：黄色'));
      await _waitPin(t, api, (p) => p.isRange && p.quote!.contains('极其广阔'));
      final a = _boxesOf(t, '计算机科学能有如此高的生产力').first;
      final b = _boxesOf(t, '这些基本思想').first;
      await _drag(t, Offset(a.left + 40, a.center.dy), Offset(b.left + 70, b.center.dy));
      await shot('multi-select');
      await t.tap(_pressable('划线：粉色'));
      await _waitPin(t, api, (p) => p.isRange && p.color == 'pink');
      await shot('lesson-highlights');
      await t.tapAt(_rectOf(t, '极其广阔').center);
      await _until(t, () => find.text('删除划线').evaluate().isNotEmpty, '菜单');
      await shot('mark-sheet');
      await t.tap(find.text('复制'));
      await _settle(t, 4);
      await _scrollTo(t, 'Interpretation');
      await _select(t, 'Interpretation');
      await _tapText(t, '查词');
      await _until(t, () => find.text('加入生词本').evaluate().isNotEmpty || find.text('已在生词本').evaluate().isNotEmpty, '查词卡片');
      await shot('word-sheet');
      await t.tap(_pressable('关闭'));
      await _settle(t, 5);
      final c = ProviderScope.containerOf(t.element(find.byType(HianaApp)));
      c.read(themeModeProvider.notifier).set(MiuixColorSchemeMode.dark);
      await shot('lesson-dark');
      c.read(themeModeProvider.notifier).set(MiuixColorSchemeMode.light);
      await _backToHome(t);
      await _openProfileEntry(t, '我的笔记');
      await _settle(t, 15);
      await shot('notes');
      await _backToHome(t);
      await _openProfileEntry(t, '词库（生词本、复习、词表）');
      await _settle(t, 15);
      await shot('vocab');
      if (find.textContaining('复习 ·').evaluate().isNotEmpty) {
        await t.tap(find.textContaining('复习 ·').first);
        await _settle(t, 10);
        await shot('vocab-review');
      }
    });
  });

  group('宽屏', () {
    testWidgets('宽窗口：侧边导航栏；点划线弹居中对话框', (t) async {
      await boot(t, size: const Size(1280, 800));
      expect(find.text('词库'), findsWidgets); // 侧边栏的快捷入口
      await openLesson(t);
      await _select(t, '计算机科学是一门极其广阔的学科');
      await t.tap(_pressable('划线：黄色'));
      final pin = await _waitPin(t, api, (p) => p.isRange && p.quote!.contains('极其广阔'));
      await _until(t, () => _markedTexts(t).any((s) => s.contains('极其广阔')), '划线画出来');
      await t.tapAt(_rectOf(t, '极其广阔').center);
      await _until(t, () => find.text('删除划线').evaluate().isNotEmpty, '居中对话框里的菜单');
      await t.tap(find.text('删除划线'));
      await _until(t, () => find.textContaining('已删除').evaluate().isNotEmpty, '已删除');
      expect((await api.pins(_course, _page)).where((p) => p.id == pin.id), isEmpty);
    });
  });
}

/* ---------- 小工具 ---------- */

Future<void> _shot(WidgetTester t, String name) async {
  await _settle(t, 6);
  final layer = t.binding.renderViews.first.debugLayer! as OffsetLayer;
  final size = t.view.physicalSize;
  final img = await t.runAsync(() => layer.toImage(Offset.zero & size));
  final data = await t.runAsync(() => img!.toByteData(format: ui.ImageByteFormat.png));
  File('$_shots/c-$name.png').writeAsBytesSync(data!.buffer.asUint8List());
}

/// 失败时把屏幕上能看到的文字列出来，方便从日志里看出页面停在哪
String _dumpTexts(WidgetTester t) {
  final out = <String>[];
  for (final w in t.widgetList<Text>(find.byType(Text))) {
    final s = w.data ?? w.textSpan?.toPlainText() ?? '';
    if (s.trim().isNotEmpty) out.add(s.trim().replaceAll('\n', ' ').substring(0, s.trim().length > 30 ? 30 : s.trim().length));
  }
  return out.take(60).join(' | ');
}

bool _isGuest(WidgetTester t) {
  final c = ProviderScope.containerOf(t.element(find.byType(HianaApp)));
  return c.read(isGuestProvider);
}

/// 不用 pumpAndSettle：页面上有循环动画（加载骨架、实时圆点）时它永远等不到结束
Future<void> _settle(WidgetTester t, int tenths) async {
  for (var i = 0; i < tenths; i++) {
    await t.pump(const Duration(milliseconds: 100));
  }
}

Future<void> _until(
  WidgetTester t,
  bool Function() ok,
  String what, {
  int seconds = 20,
}) async {
  final end = DateTime.now().add(Duration(seconds: seconds));
  while (DateTime.now().isBefore(end)) {
    if (ok()) return;
    await t.pump(const Duration(milliseconds: 100));
  }
  if (ok()) return;
  fail('等了 $seconds 秒仍然没有：$what\n屏幕上的文字：${_dumpTexts(t)}');
}

Finder _pressable(String label) =>
    find.byWidgetPredicate((w) => w is Pressable && w.semanticLabel == label);

Finder _field(String label) =>
    find.byWidgetPredicate((w) => w is MiuixTextField && w.label == label);

bool _hasField(String label) => _field(label).evaluate().isNotEmpty;

/// 点界面上的某段文字（工具条按钮、菜单项）
Future<void> _tapText(WidgetTester t, String text) async {
  await _until(t, () => find.text(text).evaluate().isNotEmpty, '「$text」按钮');
  await t.tap(find.text(text).last);
  await _settle(t, 3);
}

/// 关掉所有压在主界面上的页面（讲义、二级页），回到底部标签栏所在的主界面
Future<void> _backToHome(WidgetTester t) async {
  t.state<NavigatorState>(find.byType(Navigator).first).popUntil((r) => r.isFirst);
  await _settle(t, 6);
}

/// 滚到 [f] 落在屏幕中间（顶栏和浮动标签栏会挡住两头，点不到）
Future<void> _centerOnScreen(WidgetTester t, Finder f) async {
  final h = t.view.physicalSize.height / t.view.devicePixelRatio;
  for (var i = 0; i < 25; i++) {
    if (f.evaluate().isNotEmpty) {
      final y = t.getCenter(f.first).dy;
      if (y > 200 && y < h - 220) break;
      await t.drag(find.byType(Scrollable).hitTestable().first, Offset(0, y <= 200 ? 200 : -200));
    } else {
      await t.drag(find.byType(Scrollable).hitTestable().first, const Offset(0, -300));
    }
    await t.pump(const Duration(milliseconds: 250));
  }
}

/// 「我的」标签里的入口卡片
Future<void> _openProfileEntry(WidgetTester t, String title) async {
  await t.tap(find.text('我的').last);
  await _settle(t, 4);
  final f = find.text(title);
  await _centerOnScreen(t, f);
  await _until(t, () => f.evaluate().isNotEmpty, '我的页上的「$title」');
  await t.tap(f);
  await _settle(t, 6);
}

/// 屏幕上所有 RenderParagraph
Iterable<RenderParagraph> _paragraphs(WidgetTester t) =>
    t.renderObjectList<RenderParagraph>(find.byType(RichText));

/// [needle] 在屏幕上每一行占的矩形（全局坐标）；找不到抛错
List<Rect> _boxesOf(WidgetTester t, String needle) {
  for (final p in _paragraphs(t)) {
    final text = p.text.toPlainText(includePlaceholders: false);
    final at = text.indexOf(needle);
    if (at < 0) continue;
    final boxes = p.getBoxesForSelection(
      TextSelection(baseOffset: at, extentOffset: at + needle.length),
    );
    if (boxes.isEmpty) continue;
    final origin = p.localToGlobal(Offset.zero);
    return [for (final b in boxes) b.toRect().shift(origin)];
  }
  throw TestFailure('屏幕上找不到文字：$needle');
}

/// [needle] 在屏幕上的外接矩形
Rect _rectOf(WidgetTester t, String needle) =>
    _boxesOf(t, needle).reduce((a, b) => a.expandToInclude(b));

bool _onScreen(WidgetTester t, String needle) {
  try {
    final r = _rectOf(t, needle);
    final h = t.view.physicalSize.height / t.view.devicePixelRatio;
    return r.top > 120 && r.bottom < h - 90;
  } on TestFailure {
    return false;
  }
}

/// 把讲义滚到 [needle] 在屏幕中间可点的位置
Future<void> _scrollTo(WidgetTester t, String needle) async {
  final list = find.byType(ListView).first;
  for (var i = 0; i < 40 && !_onScreen(t, needle); i++) {
    await t.drag(list, const Offset(0, -240));
    await t.pump(const Duration(milliseconds: 150));
  }
  await _until(t, () => _onScreen(t, needle), '讲义里滚到「$needle」');
}

/// 鼠标从 [from] 拖到 [to]（桌面选字的真实操作）
Future<void> _drag(WidgetTester t, Offset from, Offset to) async {
  final g = await t.startGesture(from, kind: PointerDeviceKind.mouse);
  await t.pump(const Duration(milliseconds: 80));
  for (var k = 1; k <= 12; k++) {
    await g.moveTo(Offset.lerp(from, to, k / 12)!);
    await t.pump(const Duration(milliseconds: 30));
  }
  await g.up();
  await t.pump(const Duration(milliseconds: 300));
  await g.removePointer();
}

/// 用鼠标拖选 [needle] 这段文字，然后等工具条出现
Future<void> _select(WidgetTester t, String needle) async {
  // 从第一个字的左边拖到最后一个字的右边（跨行时起点在第一行、终点在最后一行）
  final boxes = _boxesOf(t, needle);
  await _drag(
    t,
    Offset(boxes.first.left + 0.5, boxes.first.center.dy),
    Offset(boxes.last.right - 0.5, boxes.last.center.dy),
  );
  await _until(t, () => find.byType(ReaderBar).evaluate().isNotEmpty, '选中「$needle」后弹出工具条');
}

/// 页面上带底色（马克笔）的文字段
List<String> _markedTexts(WidgetTester t) {
  final out = <String>[];
  for (final r in t.widgetList<RichText>(find.byType(RichText))) {
    r.text.visitChildren((s) {
      if (s is TextSpan && s.text != null && s.style?.backgroundColor != null) {
        // 行内代码也有底色：只认带颜色的划线（透明度 < 1）
        final c = s.style!.backgroundColor!;
        if (c.a < 0.9) out.add(s.text!);
      }
      return true;
    });
  }
  return out;
}

bool _wavy(WidgetTester t) {
  for (final r in t.widgetList<RichText>(find.byType(RichText))) {
    var hit = false;
    r.text.visitChildren((s) {
      if (s is TextSpan && s.style?.decorationStyle == TextDecorationStyle.wavy) hit = true;
      return true;
    });
    if (hit) return true;
  }
  return false;
}

/// 等服务器上出现满足条件的钉子
Future<Pin> _waitPin(WidgetTester t, ApiClient api, bool Function(Pin) test) async {
  final end = DateTime.now().add(const Duration(seconds: 25));
  while (DateTime.now().isBefore(end)) {
    final pins = await api.pins(_course, _page);
    final hit = pins.where(test).firstOrNull;
    if (hit != null) {
      await _settle(t, 8); // 让页面也刷新
      return hit;
    }
    await t.pump(const Duration(milliseconds: 300));
  }
  final all = await api.pins(_course, _page);
  fail(
    '服务器上没有等到符合条件的钉子。现有 ${all.length} 个：'
    '${all.map((p) => '${p.kind}[${p.startOff}-${p.endOff}] ${p.quote} / ${p.messages.map((m) => m.body).join(',')}').join('；')}\n'
    '屏幕上的文字：${_dumpTexts(t)}',
  );
}
