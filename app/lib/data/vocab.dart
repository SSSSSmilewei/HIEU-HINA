/// 词库（生词本）的数据结构、接口和 provider。对照网页端 src/client/dict.ts、后端 src/worker/api/vocab.ts 写成；
/// 后端改了字段，这里要一起改。接口都要登录。
library;

import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'api_client.dart';
import 'dict.dart';
import 'providers.dart';

/// 生词状态：new 新词 / learning 学习中 / known 已掌握
enum VocabStatus {
  isNew('new', '新词'),
  learning('learning', '学习中'),
  known('known', '已掌握');

  const VocabStatus(this.wire, this.label);
  final String wire;
  final String label;

  static VocabStatus parse(String? s) => VocabStatus.values.firstWhere(
    (v) => v.wire == s,
    orElse: () => VocabStatus.isNew,
  );
}

class VocabItem {
  const VocabItem({
    required this.word,
    this.note,
    this.context,
    this.course,
    this.page,
    required this.status,
    this.ease = 2.5,
    this.intervalDays = 0,
    required this.dueAt,
    this.reps = 0,
    this.lapses = 0,
    required this.createdAt,
    required this.updatedAt,
  });
  final String word;
  final String? note;
  final String? context;
  final String? course;
  final String? page;
  final VocabStatus status;
  final double ease;
  final int intervalDays;
  final int dueAt;
  final int reps;
  final int lapses;
  final int createdAt;
  final int updatedAt;

  factory VocabItem.fromJson(Map<String, dynamic> j) => VocabItem(
    word: j['word'] as String,
    note: j['note'] as String?,
    context: j['context'] as String?,
    course: j['course'] as String?,
    page: j['page'] as String?,
    status: VocabStatus.parse(j['status'] as String?),
    ease: (j['ease'] as num? ?? 2.5).toDouble(),
    intervalDays: (j['intervalDays'] as num? ?? 0).toInt(),
    dueAt: (j['dueAt'] as num? ?? 0).toInt(),
    reps: (j['reps'] as num? ?? 0).toInt(),
    lapses: (j['lapses'] as num? ?? 0).toInt(),
    createdAt: (j['createdAt'] as num? ?? 0).toInt(),
    updatedAt: (j['updatedAt'] as num? ?? 0).toInt(),
  );
}

class VocabStats {
  const VocabStats({
    this.total = 0,
    this.fresh = 0,
    this.learning = 0,
    this.known = 0,
    this.due = 0,
    this.today = 0,
  });
  final int total;
  final int fresh;
  final int learning;
  final int known;
  final int due;
  final int today;

  factory VocabStats.fromJson(Map<String, dynamic> j) => VocabStats(
    total: (j['total'] as num? ?? 0).toInt(),
    fresh: (j['new'] as num? ?? 0).toInt(),
    learning: (j['learning'] as num? ?? 0).toInt(),
    known: (j['known'] as num? ?? 0).toInt(),
    due: (j['due'] as num? ?? 0).toInt(),
    today: (j['today'] as num? ?? 0).toInt(),
  );
}

/// 批量加词每批最多多少个（后端上限）
const kBulkChunk = 500;

extension VocabApi on ApiClient {
  static String _w(String word) => Uri.encodeComponent(word);

  Future<List<VocabItem>> vocabList({String? status, bool due = false, String? q}) async {
    final qs = [
      if (status != null) 'status=$status',
      if (due) 'due=1',
      if (q != null && q.isNotEmpty) 'q=${Uri.encodeQueryComponent(q)}',
    ].join('&');
    final d = await sendList('GET', '/api/vocab${qs.isEmpty ? '' : '?$qs'}');
    return d.map((e) => VocabItem.fromJson(e as Map<String, dynamic>)).toList();
  }

  Future<VocabStats> vocabStats() async =>
      VocabStats.fromJson(await send('GET', '/api/vocab/stats'));

  /// 加词：已有就更新这次带来的语境、出处、备注
  Future<VocabItem> addVocab(
    String word, {
    String? context,
    String? course,
    String? page,
    String? note,
  }) async => VocabItem.fromJson(
    await send(
      'POST',
      '/api/vocab',
      body: {
        'word': word,
        if (context != null && context.isNotEmpty) 'context': context,
        if (course != null && course.isNotEmpty) 'course': course,
        if (page != null && page.isNotEmpty) 'page': page,
        if (note != null && note.isNotEmpty) 'note': note,
      },
    ),
  );

  /// 批量加（从词表加），自动按 500 个一批发；返回新加了几个
  Future<int> addVocabBulk(List<String> words, {String? source}) async {
    var added = 0;
    for (var i = 0; i < words.length; i += kBulkChunk) {
      final part = words.sublist(i, i + kBulkChunk > words.length ? words.length : i + kBulkChunk);
      final r = await send(
        'POST',
        '/api/vocab/bulk',
        body: {'words': part, 'source': ?source},
      );
      added += (r['added'] as num? ?? 0).toInt();
    }
    return added;
  }

  /// 改备注和 / 或状态（note 传空串 = 清除备注）
  Future<VocabItem> editVocab(String word, {String? note, VocabStatus? status}) async =>
      VocabItem.fromJson(
        await send(
          'POST',
          '/api/vocab/${_w(word)}',
          body: {'note': ?note, 'status': ?status?.wire},
        ),
      );

  /// 复习打分：0 忘了、1 模糊、2 认识、3 太简单
  Future<VocabItem> reviewVocab(String word, int grade) async => VocabItem.fromJson(
    await send('POST', '/api/vocab/${_w(word)}/review', body: {'grade': grade}),
  );

  Future<void> deleteVocab(String word) => send('DELETE', '/api/vocab/${_w(word)}');
}

/// 查词服务（分片缓存在内存和磁盘）
final dictProvider = Provider<DictService>((ref) => DictService());

final wordListsProvider = FutureProvider<List<WordList>>(
  (ref) => ref.read(dictProvider).lists(),
);

/// 我的生词（全部，筛选在本地做）。游客不请求，返回空。
final vocabListProvider = FutureProvider<List<VocabItem>>((ref) {
  if (ref.watch(isGuestProvider)) return const [];
  ref.watch(sessionProvider.select((s) => s.valueOrNull?.member?.id));
  return ref.read(apiProvider).vocabList();
});

final vocabStatsProvider = FutureProvider<VocabStats>((ref) {
  if (ref.watch(isGuestProvider)) return const VocabStats();
  ref.watch(sessionProvider.select((s) => s.valueOrNull?.member?.id));
  return ref.read(apiProvider).vocabStats();
});

/// 生词本里有哪些词（小写），查词卡片用来显示“已在生词本”
final vocabWordSetProvider = Provider<Set<String>>((ref) {
  final list = ref.watch(vocabListProvider).valueOrNull ?? const [];
  return {for (final v in list) v.word};
});

/// 生词本变了（加、改、删、复习）以后刷新列表和数字
void refreshVocab(WidgetRef ref) {
  ref.invalidate(vocabListProvider);
  ref.invalidate(vocabStatsProvider);
}

/// 同上，但不依赖界面：页面已经关掉（弹层收起、返回上一页）之后也能刷新
void refreshVocabIn(ProviderContainer c) {
  c.invalidate(vocabListProvider);
  c.invalidate(vocabStatsProvider);
}
