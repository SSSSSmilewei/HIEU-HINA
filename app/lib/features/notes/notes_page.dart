/// 我的笔记：我在所有课程讲义里的划线、想法和讨论，对照网页端 src/client/pages/Notes.tsx。
library;

import 'package:flutter/widgets.dart';
import 'package:flutter_miuix/miuix.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../app/hiana_page.dart';
import '../../app/page_transition.dart';
import '../../app/tokens.dart';
import '../../data/notes.dart';
import '../../data/providers.dart';
import '../../widgets/kit.dart';
import '../../widgets/ui.dart';
import '../auth/guest.dart';
import '../courses/lesson_page.dart';

class NotesPage extends ConsumerStatefulWidget {
  const NotesPage({super.key});

  @override
  ConsumerState<NotesPage> createState() => _NotesPageState();
}

class _NotesPageState extends ConsumerState<NotesPage> {
  NoteKind? _type;
  String? _course;
  final _search = TextEditingController();

  @override
  void initState() {
    super.initState();
    _search.addListener(() => setState(() {}));
  }

  @override
  void dispose() {
    _search.dispose();
    super.dispose();
  }

  static const _colors = {
    'yellow': Color(0xFFE7B416),
    'green': Color(0xFF3E9A73),
    'blue': Color(0xFF3B82D6),
    'pink': Color(0xFFE0568F),
    'purple': Color(0xFF8B5CD6),
  };

  @override
  Widget build(BuildContext context) {
    final h = Hx.of(context);
    final guest = ref.watch(isGuestProvider);
    final notes = ref.watch(myNotesProvider);
    Widget pad(Widget c) => Padding(padding: const EdgeInsets.symmetric(horizontal: 12), child: c);

    return HianaPage(
      title: '我的笔记',
      showBack: true,
      onRefresh: guest ? null : () => ref.refresh(myNotesProvider.future).then((_) {}, onError: (_) {}),
      children: [
        pad(
          Text(
            '汇总你在各门课程讲义里的划线、想法和讨论，点一条回到原文。',
            style: TextStyle(fontSize: 13, height: 1.5, color: h.sub),
          ),
        ),
        const SizedBox(height: 12),
        if (guest)
          pad(const EmptyCard(title: '需要登录', body: '登录后可以看到你的划线、想法和讨论。', action: LoginButtons()))
        else
          ...notes.when(
            loading: () => [pad(const Skeleton(height: 260, radius: 22))],
            error: (e, _) => [pad(ErrorCard(error: e, onRetry: () => ref.invalidate(myNotesProvider)))],
            data: (all) => _body(all, h),
          ),
      ],
    );
  }

  List<Widget> _body(List<MyNote> all, Hx h) {
    Widget pad(Widget c) => Padding(padding: const EdgeInsets.symmetric(horizontal: 12), child: c);
    if (all.isEmpty) {
      return [
        pad(
          const EmptyCard(
            title: '还没有笔记',
            body: '在讲义里选中一段文字，就可以划线、写想法或发起讨论；手机上长按选中即可。',
          ),
        ),
      ];
    }
    final courses = <String, String>{};
    for (final p in all) {
      courses[p.course] = p.courseTitle;
    }
    final q = _search.text.trim().toLowerCase();
    final rows = [
      for (final p in all)
        if ((_type == null || p.type == _type) &&
            (_course == null || p.course == _course) &&
            (q.isEmpty ||
                [p.quote, p.snippet, p.messages.isEmpty ? null : p.messages.first, p.itemTitle]
                    .any((s) => (s ?? '').toLowerCase().contains(q))))
          p,
    ];
    // 课程 → 条目 → 笔记（保持接口给的顺序：最近改动的在前）
    final byCourse = <String, ({String title, Map<String, ({String title, List<MyNote> notes})> items})>{};
    for (final p in rows) {
      final c = byCourse.putIfAbsent(p.course, () => (title: p.courseTitle, items: {}));
      c.items.putIfAbsent(p.item, () => (title: p.itemTitle, notes: [])).notes.add(p);
    }

    return [
      pad(
        HxSeg<NoteKind?>(
          flat: true,
          value: _type,
          onChanged: (v) => setState(() => _type = v),
          options: const [
            (null, '全部'),
            (NoteKind.highlight, '划线'),
            (NoteKind.thought, '想法'),
            (NoteKind.discussion, '讨论'),
          ],
        ),
      ),
      if (courses.length > 1)
        SizedBox(
          height: 52,
          child: ListView(
            scrollDirection: Axis.horizontal,
            padding: const EdgeInsets.fromLTRB(12, 10, 12, 4),
            children: [
              _chip('全部课程', _course == null, () => setState(() => _course = null)),
              for (final c in courses.entries)
                _chip(c.value, _course == c.key, () => setState(() => _course = c.key)),
            ],
          ),
        ),
      Padding(
        padding: const EdgeInsets.fromLTRB(12, 10, 12, 4),
        child: MiuixTextField(controller: _search, label: '搜索笔记内容', singleLine: true),
      ),
      if (rows.isEmpty)
        const Padding(padding: EdgeInsets.fromLTRB(12, 10, 12, 0), child: EmptyCard(title: '没有符合条件的笔记')),
      for (final c in byCourse.values) ...[
        SectionHead(c.title),
        for (final it in c.items.values) ...[
          Padding(
            padding: const EdgeInsets.fromLTRB(24, 2, 16, 6),
            child: Text(it.title, style: TextStyle(fontSize: 13, color: h.sub, fontWeight: FontWeight.w600)),
          ),
          for (final p in it.notes) Padding(padding: const EdgeInsets.fromLTRB(12, 0, 12, 10), child: _noteCard(p, h)),
        ],
      ],
    ];
  }

  Widget _chip(String text, bool on, VoidCallback onTap) {
    final h = Hx.of(context);
    return Padding(
      padding: const EdgeInsets.only(right: 8),
      child: Pressable(
        onTap: onTap,
        scale: 0.95,
        semanticLabel: text,
        child: Container(
          padding: const EdgeInsets.symmetric(horizontal: 14),
          alignment: Alignment.center,
          decoration: BoxDecoration(
            color: on ? h.tint : h.surface,
            borderRadius: BorderRadius.circular(16),
            border: Border.all(color: on ? h.accent : h.line),
          ),
          child: Text(
            text,
            style: TextStyle(fontSize: 13, fontWeight: FontWeight.w600, color: on ? h.accentText : h.sub),
          ),
        ),
      ),
    );
  }

  Widget _noteCard(MyNote p, Hx h) {
    final quote = p.shownQuote;
    final body = p.messages.isEmpty ? '' : p.messages.first.trim();
    final color = _colors[p.color] ?? h.accent;
    final tone = switch (p.type) {
      NoteKind.discussion => 'accent',
      NoteKind.thought => 'ok',
      _ => 'muted',
    };
    return HxCard(
      padding: const EdgeInsets.fromLTRB(16, 12, 16, 12),
      onTap: () => context.pushPage(LessonPage(slug: p.course, page: p.page, focusPin: p.id)),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              StateTag(p.type.label, tone: tone),
              const SizedBox(width: 8),
              Text(p.isPublic ? '公开' : '只给自己', style: TextStyle(fontSize: 12, color: h.sub)),
              if (p.kind == 'question') ...[
                const SizedBox(width: 8),
                Text(p.status == 'resolved' ? '已解决' : '未解决', style: TextStyle(fontSize: 12, color: h.sub)),
              ],
              const Spacer(),
              Text(_ago(p.updatedAt), style: TextStyle(fontSize: 12, color: h.sub)),
            ],
          ),
          if (quote.isNotEmpty) ...[
            const SizedBox(height: 8),
            Container(
              padding: const EdgeInsets.only(left: 10),
              decoration: BoxDecoration(border: Border(left: BorderSide(color: color, width: 3))),
              child: Text(
                quote,
                maxLines: 4,
                overflow: TextOverflow.ellipsis,
                style: TextStyle(fontSize: 14, height: 1.55, color: h.ink),
              ),
            ),
          ],
          if (body.isNotEmpty) ...[
            const SizedBox(height: 8),
            Text(body, style: TextStyle(fontSize: 14, height: 1.5, color: h.ink)),
          ],
          const SizedBox(height: 8),
          Text(
            [if (p.anchorLabel != null && p.anchorLabel!.isNotEmpty) p.anchorLabel!, '回到原文'].join(' · '),
            style: TextStyle(fontSize: 12, color: h.accentText),
          ),
        ],
      ),
    );
  }

  /// 相对时间：刚刚 / N 分钟前 / N 小时前 / N 天前 / 月日
  String _ago(int ms) {
    final diff = DateTime.now().millisecondsSinceEpoch - ms;
    if (diff < 60000) return '刚刚';
    if (diff < 3600000) return '${diff ~/ 60000} 分钟前';
    if (diff < 86400000) return '${diff ~/ 3600000} 小时前';
    if (diff < 7 * 86400000) return '${diff ~/ 86400000} 天前';
    return longDay(dayOfMs(ms), weekday: false);
  }
}
