import 'dart:convert';

import 'package:flutter/foundation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'api_client.dart';
import 'providers.dart';

/// 课程作业（OJ）：目录和题面是网站发布的静态文件，通过情况和提交记录走 /api/oj。
/// 在 App 里看题面、看提交记录和判题结果；写代码在网页的作业台。

int _int(Object? v) => (v as num?)?.toInt() ?? 0;

class HomeworkBrief {
  const HomeworkBrief({
    required this.course,
    required this.id,
    required this.item,
    required this.title,
    required this.semester,
    required this.language,
    required this.problems,
  });
  final String course;
  final String id;
  final String item;
  final String title;
  final String semester; // sp26 / su25 / fa24
  final String language; // zh | en
  final int problems;

  String get key => '$course/$id';

  /// 版本名：「2026 春季 · 中文」
  String get version {
    final m = RegExp(r'^(sp|su|fa)(\d{2})$').firstMatch(semester);
    final term = m == null ? semester : '20${m[2]} ${const {'sp': '春季', 'su': '夏季', 'fa': '秋季'}[m[1]]}';
    return '$term · ${language == 'zh' ? '中文' : '英文原文'}';
  }

  int get _year {
    if (semester.length < 4) return 0;
    return (int.tryParse(semester.substring(2)) ?? 0) * 10 + (const {'sp': 1, 'su': 2, 'fa': 3}[semester.substring(0, 2)] ?? 0);
  }

  factory HomeworkBrief.fromJson(Map<String, dynamic> j) => HomeworkBrief(
    course: j['course'] as String,
    id: j['id'] as String,
    item: j['item'] as String? ?? j['id'] as String,
    title: j['title'] as String,
    semester: j['semester'] as String? ?? '',
    language: j['language'] as String? ?? 'zh',
    problems: (j['problems'] as List? ?? const []).length,
  );
}

List<HomeworkBrief> _parseIndex(String text) => [
  for (final a in (jsonDecode(text) as Map<String, dynamic>)['assignments'] as List? ?? const [])
    HomeworkBrief.fromJson(a as Map<String, dynamic>),
];

/// 一个课程条目的几个版本：中文版在前，其次是新学期（和网页 ojIndex.ts 一致）
List<HomeworkBrief> homeworkOf(List<HomeworkBrief> all, String course, String item) =>
    all.where((a) => a.course == course && a.item == item).toList()..sort((a, b) {
      final zh = (b.language == 'zh' ? 1 : 0) - (a.language == 'zh' ? 1 : 0);
      return zh != 0 ? zh : b._year - a._year;
    });

class HomeworkProblem {
  const HomeworkProblem({required this.id, required this.title, required this.kind, required this.statement, required this.statementEn});
  final String id;
  final String title;
  final String kind;
  final String statement;
  final String statementEn;

  String get kindLabel => switch (kind) {
    'function' => '写函数',
    'io' => '输入输出',
    'project' => '项目',
    'wwpd' => '写出运行结果',
    'sql' => 'SQL 查询',
    'fixbug' => '改错',
    'envdiagram' => '画环境图',
    _ => '题目',
  };
}

class Homework {
  const Homework({required this.title, required this.intro, required this.source, required this.license, required this.problems});
  final String title;
  final String intro;
  final String source;
  final String license;
  final List<HomeworkProblem> problems;

  static Homework parse(String text) {
    final j = jsonDecode(text) as Map<String, dynamic>;
    return Homework(
      title: j['title'] as String,
      intro: j['intro'] as String? ?? '',
      source: j['source'] as String? ?? '',
      license: j['license'] as String? ?? '',
      problems: [
        for (final p in (j['problems'] as List? ?? const []).cast<Map<String, dynamic>>())
          HomeworkProblem(
            id: p['id'] as String,
            title: p['title'] as String,
            kind: p['kind'] as String? ?? '',
            statement: p['statement'] as String? ?? '',
            statementEn: p['statementEn'] as String? ?? '',
          ),
      ],
    );
  }
}

/// 判题结果的中文说法（src/shared/ojMeta.ts 的 VERDICT_TEXT）
String verdictText(String v) =>
    const {
      'AC': '通过',
      'WA': '答案错误',
      'TLE': '超出时间限制',
      'MLE': '超出内存限制',
      'OLE': '输出超出限制',
      'RE': '运行错误',
      'CE': '编译错误',
      'SE': '判题系统错误',
    }[v] ??
    v;

class Submission {
  const Submission({
    required this.id,
    required this.problem,
    required this.language,
    required this.verdict,
    required this.passed,
    required this.total,
    required this.timeMs,
    required this.memoryKb,
    required this.createdAt,
  });
  final String id;
  final String problem;
  final String language;
  final String verdict;
  final int passed;
  final int total;
  final int timeMs;
  final int memoryKb;
  final int createdAt;

  bool get ok => verdict == 'AC';

  factory Submission.fromJson(Map<String, dynamic> j) => Submission(
    id: '${j['id']}',
    problem: j['problem'] as String? ?? '',
    language: j['language'] as String? ?? '',
    verdict: j['verdict'] as String? ?? 'SE',
    passed: _int(j['passed']),
    total: _int(j['total']),
    timeMs: _int(j['timeMs']),
    memoryKb: _int(j['memoryKb']),
    createdAt: _int(j['createdAt']),
  );
}

class JudgeCase {
  const JudgeCase({required this.index, required this.verdict, required this.hidden, this.input, this.expected, this.actual, this.message});
  final int index;
  final String verdict;
  final bool hidden;
  final String? input;
  final String? expected;
  final String? actual;
  final String? message;

  factory JudgeCase.fromJson(Map<String, dynamic> j) => JudgeCase(
    index: _int(j['index']),
    verdict: j['verdict'] as String? ?? 'SE',
    hidden: j['hidden'] == true,
    input: j['input'] as String?,
    expected: j['expected'] as String?,
    actual: j['actual'] as String?,
    message: j['message'] as String?,
  );
}

class SubmissionDetail {
  const SubmissionDetail({required this.brief, required this.files, required this.cases, this.message});
  final Submission brief;
  final Map<String, String> files;
  final List<JudgeCase> cases;
  final String? message;

  factory SubmissionDetail.fromJson(Map<String, dynamic> j) {
    final r = j['result'] as Map<String, dynamic>? ?? const {};
    return SubmissionDetail(
      brief: Submission.fromJson(j),
      files: {
        for (final MapEntry(:key, :value) in (j['files'] as Map<String, dynamic>? ?? const {}).entries) key: '$value',
      },
      cases: [for (final c in r['cases'] as List? ?? const []) JudgeCase.fromJson(c as Map<String, dynamic>)],
      message: r['message'] as String?,
    );
  }
}

class HomeworkApi {
  const HomeworkApi(this._api);
  final ApiClient _api;

  Future<String> _text(String path) async {
    final text = utf8.decode(await _api.bytes(path), allowMalformed: true);
    // 静态文件不存在时网站回的是首页
    if (text.trimLeft().startsWith('<')) throw const ApiException('没有找到这份作业', status: 404);
    return text;
  }

  Future<List<HomeworkBrief>> index() async => compute(_parseIndex, await _text('/oj/index.json'));

  Future<Homework> load(String key) async => compute(Homework.parse, await _text('/oj/assignments/$key.json'));

  /// 我在这份作业里通过了哪些题（题号不带前缀）
  Future<Set<String>> solved(String key) async => {
    for (final s in (await _api.send('GET', '/api/oj/solved?prefix=$key/'))['solved'] as List? ?? const [])
      ((s as Map<String, dynamic>)['problem'] as String).substring(key.length + 1),
  };

  Future<List<Submission>> submissions(String problem) async => [
    for (final s in (await _api.send('GET', '/api/oj/submissions?problem=$problem'))['submissions'] as List? ?? const [])
      Submission.fromJson(s as Map<String, dynamic>),
  ];

  Future<SubmissionDetail> submission(String id) async => SubmissionDetail.fromJson(
    (await _api.send('GET', '/api/oj/submissions/$id'))['submission'] as Map<String, dynamic>,
  );
}

final homeworkApiProvider = Provider((ref) => HomeworkApi(ref.watch(apiProvider)));

final homeworkIndexProvider = FutureProvider<List<HomeworkBrief>>((ref) => ref.watch(homeworkApiProvider).index());

final homeworkProvider = FutureProvider.autoDispose.family<Homework, String>(
  (ref, key) => ref.watch(homeworkApiProvider).load(key),
);

final homeworkSolvedProvider = FutureProvider.autoDispose.family<Set<String>, String>((ref, key) {
  if (ref.watch(isGuestProvider)) return const {};
  return ref.watch(homeworkApiProvider).solved(key);
});

/// 参数是「课程/作业/题号」
final submissionsProvider = FutureProvider.autoDispose.family<List<Submission>, String>((ref, problem) {
  if (ref.watch(isGuestProvider)) return const [];
  return ref.watch(homeworkApiProvider).submissions(problem);
});

final submissionProvider = FutureProvider.autoDispose.family<SubmissionDetail, String>(
  (ref, id) => ref.watch(homeworkApiProvider).submission(id),
);
