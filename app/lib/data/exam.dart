import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'api_client.dart';
import 'providers.dart';

/// 限时测验：接口在 src/worker/api/exams.ts，题型在 src/shared/exam.ts。
/// 作答的值：单选是序号，多选是序号数组，填空和代码是文字。

int _int(Object? v) => (v as num?)?.toInt() ?? 0;

/// 分数可能带 .5；整数不显示小数点
String scoreText(num v) => v == v.roundToDouble() ? '${v.round()}' : '$v';

class ExamBrief {
  const ExamBrief({
    required this.id,
    required this.course,
    this.item,
    required this.title,
    required this.minutes,
    required this.pass,
    required this.total,
    required this.questions,
    this.mine,
  });
  final String id;
  final String course;
  final String? item;
  final String title;
  final int minutes;
  final double pass;
  final num total;
  final int questions;
  final ({num score, num max, bool passed, int attempts})? mine;

  factory ExamBrief.fromJson(Map<String, dynamic> j) {
    final m = j['mine'] as Map<String, dynamic>?;
    return ExamBrief(
      id: j['id'] as String,
      course: j['course'] as String? ?? '',
      item: j['item'] as String?,
      title: j['title'] as String,
      minutes: _int(j['minutes']),
      pass: (j['pass'] as num?)?.toDouble() ?? 0.6,
      total: j['total'] as num? ?? 0,
      questions: _int(j['questions']),
      mine: m == null
          ? null
          : (score: m['score'] as num, max: m['max'] as num, passed: m['passed'] == true, attempts: _int(m['attempts'])),
    );
  }
}

class ExamMeta {
  const ExamMeta({
    required this.title,
    required this.source,
    required this.license,
    required this.intro,
    required this.minutes,
    required this.pass,
    required this.certificate,
    required this.total,
    required this.questions,
  });
  final String title;
  final String source;
  final String license;
  final String intro;
  final int minutes;
  final double pass;
  final bool certificate;
  final num total;
  final int questions;

  factory ExamMeta.fromJson(Map<String, dynamic> j) => ExamMeta(
    title: j['title'] as String,
    source: j['source'] as String? ?? '',
    license: j['license'] as String? ?? '',
    intro: j['intro'] as String? ?? '',
    minutes: _int(j['minutes']),
    pass: (j['pass'] as num?)?.toDouble() ?? 0.6,
    certificate: j['certificate'] == true,
    total: j['total'] as num? ?? 0,
    questions: _int(j['questions']),
  );
}

/// 一道题。[correct]、[accept]、[explain] 只有交卷以后服务器才会给。
class ExamQuestion {
  const ExamQuestion({
    required this.id,
    required this.type,
    required this.points,
    required this.prompt,
    this.choices = const [],
    this.pick,
    this.multiline = false,
    this.starter = '',
    this.correct = const {},
    this.accept = const [],
    this.explain = '',
  });
  final String id;
  final String type; // choice | multi | text | code
  final num points;
  final String prompt;
  final List<String> choices;
  final int? pick;
  final bool multiline;
  final String starter;
  final Set<int> correct;
  final List<String> accept;
  final String explain;

  factory ExamQuestion.fromJson(Map<String, dynamic> j) => ExamQuestion(
    id: j['id'] as String,
    type: j['type'] as String,
    points: j['points'] as num? ?? 0,
    prompt: j['prompt'] as String? ?? '',
    choices: [for (final c in j['choices'] as List? ?? const []) c as String],
    pick: (j['pick'] as num?)?.toInt(),
    multiline: j['multiline'] == true,
    starter: j['starter'] as String? ?? '',
    correct: {
      if (j['answer'] is num) (j['answer'] as num).toInt(),
      for (final a in j['answers'] as List? ?? const []) (a as num).toInt(),
    },
    accept: [for (final a in j['accept'] as List? ?? const []) a as String],
    explain: j['explain'] as String? ?? '',
  );
}

class ExamSection {
  const ExamSection(this.title, this.intro, this.questions);
  final String title;
  final String intro;
  final List<ExamQuestion> questions;

  static List<ExamSection> listOf(Map<String, dynamic>? paper) => [
    for (final s in (paper?['sections'] as List? ?? const []).cast<Map<String, dynamic>>())
      ExamSection(s['title'] as String? ?? '', s['intro'] as String? ?? '', [
        for (final q in s['questions'] as List? ?? const []) ExamQuestion.fromJson(q as Map<String, dynamic>),
      ]),
  ];
}

class ExamAttempt {
  const ExamAttempt({
    required this.id,
    required this.deadline,
    required this.now,
    required this.answers,
    this.submittedAt,
    this.score,
    this.maxScore,
    this.passed = false,
    this.detail = const {},
  });
  final String id;
  final int deadline;
  final int now; // 服务器时间，倒计时以它为准
  final Map<String, Object?> answers;
  final int? submittedAt;
  final num? score;
  final num? maxScore;
  final bool passed;
  final Map<String, ({num got, num points, String note})> detail;

  bool get active => submittedAt == null;

  factory ExamAttempt.fromJson(Map<String, dynamic> j) => ExamAttempt(
    id: j['id'] as String,
    deadline: _int(j['deadline']),
    now: _int(j['now']),
    answers: {...?(j['answers'] as Map<String, dynamic>?)},
    submittedAt: (j['submittedAt'] as num?)?.toInt(),
    score: j['score'] as num?,
    maxScore: j['maxScore'] as num?,
    passed: j['passed'] == true,
    detail: {
      for (final d in (j['detail'] as List? ?? const []).cast<Map<String, dynamic>>())
        d['id'] as String: (got: d['got'] as num, points: d['points'] as num, note: d['note'] as String? ?? ''),
    },
  );
}

class ExamState {
  const ExamState({this.meta, required this.paper, this.attempt});
  final ExamMeta? meta;
  final List<ExamSection> paper;
  final ExamAttempt? attempt;

  factory ExamState.fromJson(Map<String, dynamic> j) => ExamState(
    meta: j['exam'] is Map<String, dynamic> ? ExamMeta.fromJson(j['exam'] as Map<String, dynamic>) : null,
    paper: ExamSection.listOf(j['paper'] as Map<String, dynamic>?),
    attempt: j['attempt'] is Map<String, dynamic> ? ExamAttempt.fromJson(j['attempt'] as Map<String, dynamic>) : null,
  );
}

class ExamApi {
  const ExamApi(this._api);
  final ApiClient _api;

  Future<List<ExamBrief>> list() async => [
    for (final e in (await _api.send('GET', '/api/exams'))['exams'] as List? ?? const [])
      ExamBrief.fromJson(e as Map<String, dynamic>),
  ];

  Future<ExamState> open(String id) async => ExamState.fromJson(await _api.send('GET', '/api/exams/$id'));

  Future<ExamState> start(String id) async => ExamState.fromJson(await _api.send('POST', '/api/exams/$id/start'));

  Future<void> save(String id, String attempt, Map<String, Object?> answers) =>
      _api.send('PUT', '/api/exams/$id/answers', body: {'attempt': attempt, 'answers': answers});

  Future<ExamState> submit(String id, String attempt, Map<String, Object?> answers) async => ExamState.fromJson(
    await _api.send('POST', '/api/exams/$id/submit', body: {'attempt': attempt, 'answers': answers}),
  );
}

final examApiProvider = Provider((ref) => ExamApi(ref.watch(apiProvider)));

/// 全部测验和我的最好成绩
final examsProvider = FutureProvider<List<ExamBrief>>((ref) {
  ref.watch(sessionProvider.select((s) => s.valueOrNull?.member?.id));
  return ref.watch(examApiProvider).list();
});
