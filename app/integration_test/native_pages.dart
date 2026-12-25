/// 公式、中英对照、请假、限时测验、作业、新生任务的集成测试。由 app_test.dart 调用（小工具在那边）。
library;

import 'package:flutter/widgets.dart';
import 'package:flutter_miuix/miuix.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hiana_app/app/home_shell.dart';
import 'package:hiana_app/app/miuix_root.dart';
import 'package:hiana_app/app/page_transition.dart';
import 'package:hiana_app/data/exam.dart';
import 'package:hiana_app/data/homework.dart';
import 'package:hiana_app/data/leave.dart';
import 'package:hiana_app/data/providers.dart';
import 'package:hiana_app/features/checkin/checkin_page.dart';
import 'package:hiana_app/features/courses/lesson_lang.dart';
import 'package:hiana_app/features/courses/lesson_page.dart';
import 'package:hiana_app/features/exam/exam_page.dart';
import 'package:hiana_app/features/homework/homework_page.dart';
import 'package:hiana_app/features/homework/submission_page.dart';
import 'package:hiana_app/features/leave/leave_form.dart';
import 'package:hiana_app/features/start/start_page.dart';
import 'package:hiana_app/widgets/kit.dart';
import 'package:hiana_app/widgets/math_view.dart';
import 'package:hiana_app/widgets/ui.dart';

typedef Boot = Future<void> Function(WidgetTester t, {List<Override> overrides});
typedef Until = Future<void> Function(WidgetTester t, bool Function() ok, String what, {int seconds});
typedef Shot = Future<void> Function(WidgetTester t, String name);

/// 本机没有判题服务，提交记录用固定的样例；题目和目录仍然读真实的静态文件
class _SampleSubmissions extends HomeworkApi {
  const _SampleSubmissions(super.api);

  static final _row = <String, dynamic>{
    'id': 'sample',
    'problem': 'cs61a/lab01/falling',
    'language': 'python',
    'verdict': 'WA',
    'passed': 3,
    'total': 5,
    'timeMs': 48,
    'memoryKb': 10240,
    'createdAt': 1796000000000,
  };

  @override
  Future<List<Submission>> submissions(String problem) async => [
    Submission.fromJson({..._row, 'verdict': 'AC', 'passed': 5}),
    Submission.fromJson(_row),
  ];

  @override
  Future<SubmissionDetail> submission(String id) async => SubmissionDetail.fromJson({
    ..._row,
    'files': {'lab01.py': 'def falling(n, k):\n    total = 1\n    while k > 0:\n        total, n, k = total * n, n - 1, k - 1\n    return total\n'},
    'result': {
      'cases': [
        {'index': 1, 'verdict': 'AC', 'hidden': false, 'input': 'falling(6, 3)', 'expected': '120', 'actual': '120'},
        {'index': 2, 'verdict': 'WA', 'hidden': false, 'input': 'falling(4, 0)', 'expected': '1', 'actual': '4', 'message': '第 1 行不同'},
        {'index': 3, 'verdict': 'AC', 'hidden': true},
      ],
    },
  });
}

void nativePagesTests({required Boot boot, required Until until, required Shot shot, required bool shots}) {
  ProviderContainer container(WidgetTester t) => ProviderScope.containerOf(t.element(find.byType(HianaApp)));

  void open(WidgetTester t, Widget page) => t.element(find.byType(HomeShell)).pushPage(page);

  Future<void> themes(WidgetTester t, String name) async {
    if (!shots) return;
    await shot(t, '$name-light');
    container(t).read(themeModeProvider.notifier).set(MiuixColorSchemeMode.dark);
    await shot(t, '$name-dark');
    container(t).read(themeModeProvider.notifier).set(MiuixColorSchemeMode.light);
    await t.pump(const Duration(milliseconds: 300));
  }

  Finder button(String text) => find.widgetWithText(HxButton, text);

  Future<void> reach(WidgetTester t, Finder f) async {
    await t.pump(const Duration(milliseconds: 600)); // 等换页动画走完，动画中点不到
    final h = t.view.physicalSize.height;
    for (var i = 0; i < 40; i++) {
      if (f.evaluate().isNotEmpty) {
        final y = t.getCenter(f.first).dy;
        if (y > 160 && y < h - 160) return;
        await t.drag(find.byType(ListView).last, Offset(0, y <= 160 ? 160 : -160));
      } else {
        await t.drag(find.byType(ListView).last, const Offset(0, -400));
      }
      await t.pump(const Duration(milliseconds: 200));
    }
  }

  group('原生页面', () {
    testWidgets('讲义：公式、中文 / 英文 / 对照三档', (t) async {
      await boot(t);
      open(t, const LessonPage(slug: 'mitla', page: 'ses1-2-notes'));
      await until(t, () => find.byType(MathBox).evaluate().isNotEmpty, '公式排出来', seconds: 40);
      await reach(t, find.byType(DisplayMath));
      await themes(t, 'math');
      container(t).read(lessonLangProvider.notifier).set(LessonLang.both);
      await until(t, () => find.byType(MathBox).evaluate().isNotEmpty, '对照');
      for (var i = 0; i < 20 && find.byType(LessonLangSwitch).evaluate().isEmpty; i++) {
        await t.drag(find.byType(ListView).last, const Offset(0, 500));
        await t.pump(const Duration(milliseconds: 200));
      }
      await themes(t, 'bilingual');
      await t.tap(find.descendant(of: find.byType(LessonLangSwitch), matching: find.text('英文')));
      await until(t, () => container(t).read(lessonLangProvider) == LessonLang.en, '切到英文');
      await themes(t, 'english');
      await t.tap(find.descendant(of: find.byType(LessonLangSwitch), matching: find.text('中文')));
      await until(t, () => container(t).read(lessonLangProvider) == LessonLang.zh, '切回中文');
    });

    testWidgets('请假：提交、显示、撤回', (t) async {
      await boot(t);
      open(t, const CheckinPage(standalone: true));
      await until(t, () => find.text('还没有请假记录').evaluate().isNotEmpty, '请假一节');
      expect(find.text('大创场地'), findsNothing);
      await reach(t, button('申请请假'));
      await themes(t, 'checkin');
      await t.tap(button('申请请假'));
      await until(t, () => find.byType(LeaveFormPage).evaluate().isNotEmpty, '申请页');
      await t.pump(const Duration(milliseconds: 600));
      // 默认是最近的晚自习日；把结束日期往后拨两天
      final wheel = find.byType(MiuixNumberPicker).last;
      final before = t.widget<MiuixNumberPicker>(wheel).value;
      await t.drag(wheel, const Offset(0, -38 * 2));
      await until(t, () => t.widget<MiuixNumberPicker>(wheel).value > before, '日期滚轮能拨动');
      await t.enterText(find.byType(EditableText), '参加学院组织的比赛');
      await t.pump(const Duration(milliseconds: 300));
      await themes(t, 'leave-form');
      await reach(t, button('提交申请'));
      await t.tap(button('提交申请'));
      await until(t, () => find.text('待审批').evaluate().isNotEmpty, '回到签到页，显示待审批');
      final api = container(t).read(leaveApiProvider);
      expect((await api.mine()).leaves.first.reason, '参加学院组织的比赛');
      await reach(t, find.text('撤回'));
      await themes(t, 'leave-list');
      await t.tap(find.text('撤回').first);
      await until(t, () => find.text('撤回这条请假？').evaluate().isNotEmpty, '确认框');
      await t.pump(const Duration(milliseconds: 500));
      await t.tap(find.text('撤回').last);
      await until(t, () => find.text('已撤回').evaluate().isNotEmpty, '已撤回');
      expect((await api.mine()).leaves.first.status, 'cancelled');
    });

    testWidgets('限时测验：开考、作答自动保存、离开提示、交卷看结果', (t) async {
      const id = 'mitla-exam1';
      await boot(t);
      open(t, const ExamPage(id: id));
      await until(t, () => button('开始测验（开始后计时）').evaluate().isNotEmpty, '说明页');
      await themes(t, 'exam-intro');
      await reach(t, button('开始测验（开始后计时）'));
      await t.tap(button('开始测验（开始后计时）'));
      await until(t, () => find.text('已保存').evaluate().isNotEmpty, '开考');
      final api = container(t).read(examApiProvider);
      final paper = await api.open(id);
      final questions = [for (final s in paper.paper) ...s.questions];
      expect(questions.every((q) => q.correct.isEmpty && q.accept.isEmpty && q.explain.isEmpty), isTrue, reason: '开考中不给答案');
      final choice = questions.firstWhere((q) => q.type == 'choice');
      final mark = find.descendant(
        of: find.byKey(ValueKey('${paper.attempt!.id}/${choice.id}')),
        matching: find.byWidgetPredicate((w) => w is Pressable),
      );
      await reach(t, mark);
      await t.tap(mark.first);
      await until(t, () => find.text('未保存').evaluate().isNotEmpty, '未保存');
      await until(t, () => find.text('已保存').evaluate().isNotEmpty, '两秒后自动保存');
      expect((await api.open(id)).attempt!.answers[choice.id], 0);
      await themes(t, 'exam');
      expect(find.text('正确答案'), findsNothing);
      // 返回时提醒测验还在计时
      await t.binding.handlePopRoute();
      await until(t, () => find.text('离开测验页面？').evaluate().isNotEmpty, '离开提示');
      await t.pump(const Duration(milliseconds: 500));
      await t.tap(find.text('取消').last);
      await t.pump(const Duration(seconds: 1));
      await t.tap(button('交卷'));
      await until(t, () => find.text('确定交卷？').evaluate().isNotEmpty, '确认交卷');
      await t.pump(const Duration(milliseconds: 500));
      await t.tap(find.text('交卷').last);
      await until(t, () => button('再考一次').evaluate().isNotEmpty, '成绩');
      expect((await api.open(id)).attempt!.submittedAt, isNotNull);
      await themes(t, 'exam-result');
      await reach(t, find.text('正确答案'));
      expect(find.text('正确答案'), findsWidgets);
      await themes(t, 'exam-answers');
    });

    testWidgets('作业：入口、题面、提交记录、判题结果', (t) async {
      await boot(t, overrides: [homeworkApiProvider.overrideWith((ref) => _SampleSubmissions(ref.watch(apiProvider)))]);
      final all = await container(t).read(homeworkIndexProvider.future);
      final a = all.firstWhere((x) => x.course == 'cs61a' && x.language == 'zh');
      open(t, HomeworkPage(brief: a));
      await until(t, () => find.byType(ListRow).evaluate().isNotEmpty, '题目列表');
      await themes(t, 'homework');
      final row = find.byType(ListRow).first;
      await reach(t, row);
      await t.tap(row);
      await until(t, () => find.byType(ProblemPage).evaluate().isNotEmpty, '题面');
      await reach(t, find.text('答案错误'));
      await themes(t, 'problem');
      await t.tap(find.text('答案错误'));
      await until(t, () => find.byType(SubmissionPage).evaluate().isNotEmpty, '判题结果');
      await until(t, () => find.text('用例 2').evaluate().isNotEmpty, '用例');
      await themes(t, 'submission');
    });

    testWidgets('新生任务：我已完成、撤销', (t) async {
      await boot(t);
      open(t, const StartPage());
      await until(t, () => button('我已完成').evaluate().isNotEmpty, '我已完成');
      await reach(t, button('我已完成'));
      await themes(t, 'start');
      await t.tap(button('我已完成'));
      await until(t, () => button('撤销').evaluate().isNotEmpty, '已完成，可以撤销');
      expect(await container(t).read(apiProvider).cs50Done(), (done: true, self: true));
      await t.tap(button('撤销'));
      await until(t, () => button('我已完成').evaluate().isNotEmpty, '撤销以后');
      expect((await container(t).read(apiProvider).cs50Done()).done, isFalse);
    });
  });
}
