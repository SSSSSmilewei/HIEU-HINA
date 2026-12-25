// 请假日期规则、测验和作业的数据解析、出错提示卡片、错误兜底。
import 'package:flutter/widgets.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hiana_app/app/error_guard.dart';
import 'package:hiana_app/data/exam.dart';
import 'package:hiana_app/data/homework.dart';
import 'package:hiana_app/data/leave.dart';
import 'package:hiana_app/data/models.dart';
import 'package:hiana_app/features/exam/exam_page.dart' show clockText;

void main() {
  test('请假的日期规则与网页 src/shared/leave.ts 一致', () {
    const days = [1, 2, 4]; // 周一、二、四；2026-12-24 是周四
    String? check(String from, String to) => checkLeaveRange(from, to, '2026-12-24', days);
    expect(check('2026-12-24', '2026-12-24'), isNull);
    expect(check('2026-12-25', '2026-12-24'), '结束日期不能早于开始日期');
    expect(check('2026-12-24', '2027-01-23'), isNull);
    expect(check('2026-12-24', '2027-01-24'), startsWith('一次最多请 31 天'));
    expect(check('2026-12-23', '2026-12-24'), startsWith('不能为已经过去的日期请假'));
    expect(check('2027-02-22', '2027-02-23'), '最多提前 60 天申请');
    expect(check('2026-12-25', '2026-12-27'), '这段时间里没有晚自习，不用请假');
  });

  test('测验：开考中没有答案，交卷后带答案和得分', () {
    Map<String, dynamic> state(Map<String, dynamic> extra, Object? submitted) => {
      'paper': {
        'sections': [
          {
            'title': '一',
            'questions': [
              {'id': 'q1', 'type': 'multi', 'points': 2, 'prompt': '选', 'choices': ['a', 'b', 'c'], 'pick': 2, ...extra},
            ],
          },
        ],
      },
      'attempt': {
        'id': 'x', 'deadline': 10, 'now': 5, 'answers': {'q1': [0]}, 'submittedAt': submitted,
        if (submitted != null) ...{'score': 1.5, 'maxScore': 2, 'passed': true, 'detail': [{'id': 'q1', 'points': 2, 'got': 1.5}]},
      },
    };
    final doing = ExamState.fromJson(state({}, null));
    expect(doing.attempt!.active, isTrue);
    expect(doing.paper.single.questions.single.correct, isEmpty);
    final done = ExamState.fromJson(state({'answers': [0, 2], 'explain': '讲解'}, 9));
    expect(done.attempt!.active, isFalse);
    expect(done.paper.single.questions.single.correct, {0, 2});
    expect(scoreText(done.attempt!.detail['q1']!.got), '1.5');
    expect(scoreText(2.0), '2');
  });

  test('倒计时的写法', () {
    expect(clockText(3600000 + 5 * 60000 + 9000), '1:05:09');
    expect(clockText(4 * 60000 + 32900), '4:32');
    expect(clockText(-5), '0:00');
  });

  test('同一份作业的几个版本：中文在前，其次新学期', () {
    HomeworkBrief brief(String id, String semester, String language) => HomeworkBrief.fromJson({
      'course': 'cs61a', 'id': id, 'item': 'lab01', 'title': id, 'semester': semester, 'language': language, 'problems': [1, 2],
    });
    final list = homeworkOf(
      [brief('a', 'fa24', 'en'), brief('b', 'sp26', 'en'), brief('c', 'fa20', 'zh')],
      'cs61a',
      'lab01',
    );
    expect(list.map((x) => x.id), ['c', 'b', 'a']);
    expect(list.first.version, '2020 秋季 · 中文');
    expect(list.first.problems, 2);
  });

  test('课程包里的英文版标记', () {
    expect(LessonRef.fromJson(const {'id': 'a', 'title': 'A'}).hasEn, isFalse);
    expect(LessonRef.fromJson(const {'id': 'a', 'title': 'A', 'hasEn': true}).hasEn, isTrue);
    expect(LessonRef.fromJson(const {'id': 'a', 'title': 'A', 'bodyEn': '# A'}).hasEn, isTrue);
  });

  testWidgets('某一块构建失败时显示中文提示，页面其余部分照常', (t) async {
    final onError = FlutterError.onError;
    final builder = ErrorWidget.builder;
    installErrorGuard();
    FlutterError.onError = (_) {};
    await t.pumpWidget(
      Directionality(
        textDirection: TextDirection.ltr,
        child: Column(
          children: [
            const Text('其余内容'),
            Builder(builder: (_) => throw StateError('坏了')),
          ],
        ),
      ),
    );
    FlutterError.onError = onError;
    ErrorWidget.builder = builder;
    expect(find.text('其余内容'), findsOneWidget);
    expect(find.text('这部分内容暂时无法显示'), findsOneWidget);
  });
}
