/// 「我的笔记」：GET /api/pins/mine 的返回（划线、想法、讨论）。字段见 docs/annotations.md 3.1。
library;

import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'api_client.dart';
import 'providers.dart';

/// 笔记类型：划线 = 没有留言的 note；想法 = 带留言的 note；讨论 = question
enum NoteKind {
  highlight('划线'),
  thought('想法'),
  discussion('讨论');

  const NoteKind(this.label);
  final String label;
}

class MyNote {
  const MyNote({
    required this.id,
    required this.course,
    required this.courseTitle,
    required this.item,
    required this.itemTitle,
    required this.page,
    required this.kind,
    this.anchorLabel,
    this.snippet,
    this.quote,
    this.color,
    this.style,
    required this.status,
    required this.updatedAt,
    required this.messages,
    this.isPublic = false,
  });
  final String id;
  final String course;
  final String courseTitle;
  final String item;
  final String itemTitle;
  final String page;

  /// note | question
  final String kind;
  final String? anchorLabel;
  final String? snippet;
  final String? quote;
  final String? color;
  final String? style;
  final String status;
  final int updatedAt;
  final bool isPublic;

  /// 留言正文（第一条是自己写的想法 / 问题）
  final List<String> messages;

  NoteKind get type => kind == 'question'
      ? NoteKind.discussion
      : (messages.any((m) => m.trim().isNotEmpty) ? NoteKind.thought : NoteKind.highlight);

  /// 引用的原文：优先 quote，旧钉子退回 snippet
  String get shownQuote => (quote?.trim().isNotEmpty ?? false) ? quote!.trim() : (snippet ?? '').trim();

  factory MyNote.fromJson(Map<String, dynamic> j) => MyNote(
    id: j['id'] as String,
    course: j['course'] as String? ?? '',
    courseTitle: j['courseTitle'] as String? ?? j['course'] as String? ?? '',
    item: j['item'] as String? ?? '',
    itemTitle: j['itemTitle'] as String? ?? j['item'] as String? ?? '',
    page: j['page'] as String? ?? '',
    kind: j['kind'] as String? ?? 'question',
    anchorLabel: j['anchorLabel'] as String?,
    snippet: j['snippet'] as String?,
    quote: j['quote'] as String?,
    color: j['color'] as String?,
    style: j['style'] as String?,
    status: j['status'] as String? ?? 'open',
    updatedAt: (j['updatedAt'] as num? ?? 0).toInt(),
    isPublic: j['isPublic'] == true,
    messages: [
      for (final m in (j['messages'] as List? ?? const []))
        if (m is Map && m['agent'] != true) (m['body'] as String? ?? ''),
    ],
  );
}

extension NotesApi on ApiClient {
  Future<List<MyNote>> myNotes() async {
    final d = await sendList('GET', '/api/pins/mine');
    return d.map((e) => MyNote.fromJson(e as Map<String, dynamic>)).toList();
  }
}

final myNotesProvider = FutureProvider<List<MyNote>>((ref) {
  if (ref.watch(isGuestProvider)) return const [];
  ref.watch(sessionProvider.select((s) => s.valueOrNull?.member?.id));
  return ref.read(apiProvider).myNotes();
});
