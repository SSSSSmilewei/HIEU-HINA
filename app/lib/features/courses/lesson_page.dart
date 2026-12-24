import 'dart:async';

import 'package:flutter/services.dart';
import 'package:flutter/widgets.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../app/hiana_page.dart';
import '../../app/page_transition.dart';
import '../../app/tokens.dart';
import '../../data/api_client.dart';
import '../../data/models.dart';
import '../../data/pins.dart';
import '../../data/providers.dart';
import '../../widgets/markdown_view.dart';
import '../../widgets/ui.dart';
import '../auth/guest.dart';
import 'course_page.dart';
import 'lesson_lang.dart';
import '../exam/exam_entry.dart';
import '../homework/homework_entry.dart';
import '../pins/anchor.dart';
import '../pins/mark_sheet.dart';
import '../pins/pins_section.dart';
import '../vocab/word_sheet.dart';
import 'practice_card.dart';
import '../../data/local_library.dart';

/// 讲义里的链接：站内课程页、讲义页在 App 里打开，其余交给浏览器。
void openHref(BuildContext context, String href) {
  final lesson = RegExp(r'^/courses/([\w-]+)/learn/([\w-]+)').firstMatch(href);
  if (lesson != null) {
    context.pushPage(LessonPage(slug: lesson[1]!, page: lesson[2]!));
    return;
  }
  final course = RegExp(r'^/courses/([\w-]+)/?(#.*)?$').firstMatch(href);
  if (course != null) {
    context.pushPage(CoursePage(slug: course[1]!));
    return;
  }
  final uri = Uri.tryParse(href.startsWith('/') ? '$kBaseUrl$href' : href);
  if (uri != null &&
      (uri.scheme == 'https' ||
          uri.scheme == 'http' ||
          uri.scheme == 'mailto')) {
    // Linux 没装 xdg-open 这类情况下 launchUrl 会抛异常；不让它变成未处理的错误
    launchUrl(uri, mode: LaunchMode.externalApplication).then(
      (ok) {
        if (!ok && context.mounted) showHxToast(context, '没能打开链接，可以复制后到浏览器里打开', error: true);
      },
      onError: (Object _) {
        if (context.mounted) showHxToast(context, '没能打开链接，可以复制后到浏览器里打开', error: true);
      },
    );
  }
}

/// 条目的一页：正文、这一项的其他页、视频和链接、练手题、标记完成、上一页下一页。
/// [page] 是页面 id；没有页面的条目用条目 id。
class LessonPage extends ConsumerStatefulWidget {
  const LessonPage({
    super.key,
    required this.slug,
    required this.page,
    this.focusPin,
  });
  final String slug;
  final String page;

  /// 从「我的笔记」跳来时要定位的钉子 id：加载后滚到它所在的那一块并短暂高亮
  final String? focusPin;

  @override
  ConsumerState<LessonPage> createState() => _LessonPageState();
}

class _LessonPageState extends ConsumerState<LessonPage> {
  final _scroll = ScrollController();
  final _focusKey = GlobalKey();
  final _selection = ReaderSelectionController();
  bool _glow = false;
  bool _seeking = false;
  bool _sought = false;
  Timer? _glowTimer;

  @override
  void dispose() {
    _glowTimer?.cancel();
    _scroll.dispose();
    super.dispose();
  }

  /// 钉子所在的那一块还没排出来（列表只构建看得到的部分）：一屏一屏往下翻，直到找到再对齐过去
  void _seek() {
    if (_seeking || _sought) return;
    _seeking = true;
    var tries = 0;
    void step() {
      if (!mounted) return;
      final ctx = _focusKey.currentContext;
      if (ctx != null) {
        _sought = true;
        _seeking = false;
        Scrollable.ensureVisible(
          ctx,
          alignment: 0.25,
          duration: const Duration(milliseconds: 350),
          curve: Curves.easeOut,
        );
        setState(() => _glow = true);
        _glowTimer = Timer(const Duration(milliseconds: 2400), () {
          if (mounted) setState(() => _glow = false);
        });
        return;
      }
      if (_scroll.hasClients && tries++ < 400) {
        final pos = _scroll.position;
        if (pos.pixels < pos.maxScrollExtent - 1) {
          _scroll.jumpTo(
            (pos.pixels + pos.viewportDimension * 0.8).clamp(
              0.0,
              pos.maxScrollExtent,
            ),
          );
        } else if (tries > 6) {
          // 翻到底也没有：这段原文在当前讲义里找不到，不再找
          _sought = true;
          _seeking = false;
          return;
        }
      }
      WidgetsBinding.instance.addPostFrameCallback((_) => step());
    }

    WidgetsBinding.instance.addPostFrameCallback((_) => step());
  }

  @override
  Widget build(BuildContext context) {
    final slug = widget.slug;
    final page = widget.page;
    final ref = this.ref;
    final h = Hx.of(context);
    final pkgAsync = ref.watch(packageProvider(slug));
    final detail = ref.watch(courseProvider(slug)).valueOrNull;
    final pkg = pkgAsync.valueOrNull;
    final at = pkg?.locate(page);
    final item = at?.$1;
    final pg = at?.$2;
    // 正文按选择的语言取（lesson_lang.dart）
    final body = pg == null ? null : watchLesson(ref, slug, pg);
    if (widget.focusPin != null &&
        !_sought &&
        !_seeking &&
        (body?.hasValue ?? false) &&
        ref.watch(pinsProvider('$slug/$page')).hasValue) {
      _seek();
    }
    final title = item == null
        ? '讲义'
        : (pg != null && item.pages.length > 1
              ? '${item.title} · ${pg.title}'
              : item.title);

    final flat = <(CourseItem, String, String)>[];
    if (pkg != null) {
      for (final it in pkg.items) {
        if (it.pages.isEmpty) {
          flat.add((it, it.id, it.title));
        } else {
          for (final p in it.pages) {
            flat.add((it, p.id, p.title));
          }
        }
      }
    }
    final idx = flat.indexWhere((x) => x.$2 == page);
    final prev = idx > 0 ? flat[idx - 1] : null;
    final next = idx >= 0 && idx < flat.length - 1 ? flat[idx + 1] : null;
    final done = item != null && (detail?.done.contains(item.id) ?? false);
    final lastPage =
        item != null && (item.pages.isEmpty || item.pages.last.id == page);
    void go(String id) => Navigator.of(context).pushReplacement(
      MiuixPageRoute<void>(
        builder: (_) => LessonPage(slug: slug, page: id),
      ),
    );

    Future<void> toggle() async {
      if (item == null) return;
      if (!isLocalSlug(slug) && requireLogin(context, ref)) return;
      HapticFeedback.lightImpact();
      final container = ProviderScope.containerOf(context);
      try {
        await container.read(apiProvider).setItemDone(slug, item.id, !done);
        if (!mounted) return;
        refreshLearning(ref);
        container.invalidate(courseProvider(slug));
      } on ApiException catch (e) {
        if (context.mounted) showHxToast(context, e.message, error: true);
      }
    }

    /// 长按练手题：登录后打开“发起讨论”
    void pinAt(PinAnchor a) {
      if (slug.startsWith('local-') || requireLogin(context, ref)) return;
      HapticFeedback.mediumImpact();
      context.pushPage(NewPinPage(course: slug, page: page, anchor: a));
    }

    /// 选中文字后的动作：划线（不写字的标记）、写想法、讨论、查词、复制
    Future<void> select(
      ReaderSelection sel,
      ReaderAct act, {
      String? color,
      String? style,
    }) async {
      final a = sel.anchor;
      switch (act) {
        case ReaderAct.copy:
          await Clipboard.setData(ClipboardData(text: sel.text));
          if (context.mounted) showHxToast(context, '已复制');
        case ReaderAct.lookup:
          showWordSheet(
            context,
            word: sel.text.trim(),
            sentence: sel.sentence,
            course: slug,
            page: page,
          );
        case ReaderAct.highlight:
          if (requireLogin(context, ref)) return;
          HapticFeedback.selectionClick();
          // 请求回来时页面可能已经退出：刷新用容器，不用页面的 ref
          final container = ProviderScope.containerOf(context);
          try {
            await container
                .read(apiProvider)
                .createPin(
                  course: slug,
                  page: page,
                  anchorKey: a.anchorKey,
                  anchorLabel: sel.label,
                  snippet: sel.snippet.isEmpty ? null : sel.snippet,
                  body: '',
                  kind: 'note',
                  startOff: a.startOff,
                  endOff: a.endOff,
                  quote: a.quote,
                  prefix: a.prefix,
                  suffix: a.suffix,
                  color: color,
                  style: style,
                );
            container.invalidate(pinsProvider('$slug/$page'));
          } on ApiException catch (e) {
            if (context.mounted) showHxToast(context, e.message, error: true);
          }
        case ReaderAct.thought || ReaderAct.discuss:
          if (requireLogin(context, ref)) return;
          context.pushPage(
            NewPinPage(
              course: slug,
              page: page,
              anchor: PinAnchor(
                key: a.anchorKey,
                label: sel.label,
                snippet: sel.snippet,
              ),
              range: a,
              mode: act == ReaderAct.thought
                  ? NewPinMode.thought
                  : NewPinMode.discuss,
            ),
          );
      }
    }

    /// 点已有划线弹出的菜单里的动作：用这条钉子的原文当选区
    void markAct(Pin p, ReaderAct act) {
      final quote = p.quote ?? '';
      select(
        ReaderSelection(
          anchor: TextAnchor(
            anchorKey: p.anchorKey,
            startOff: p.startOff ?? 0,
            endOff: p.endOff ?? quote.length,
            quote: quote,
            prefix: p.prefix ?? '',
            suffix: p.suffix ?? '',
          ),
          label: p.anchorLabel ?? '这一页',
          snippet: p.snippet ?? '',
          text: quote,
          sentence: quote,
        ),
        act,
      );
    }

    if (pkg == null) {
      return HianaPage(
        title: '讲义',
        showBack: true,
        children: [
          Padding(
            padding: const EdgeInsets.all(12),
            child: pkgAsync.hasError
                ? ErrorCard(
                    error: pkgAsync.error!,
                    onRetry: () => ref.invalidate(packageProvider(slug)),
                  )
                : const Skeleton(height: 400, radius: 12),
          ),
        ],
      );
    }
    if (item == null) {
      return const HianaPage(
        title: '讲义',
        showBack: true,
        children: [
          Padding(
            padding: EdgeInsets.all(12),
            child: EmptyCard(title: '没有这一页'),
          ),
        ],
      );
    }

    final hasHomework = !slug.startsWith('local-') && watchHomework(ref, slug, item.id).isNotEmpty;
    // 整页只有讲义正文是一个选择区；标题、按钮、练手题、讨论列表不参与选择
    final bodyBlocks = <Widget>{};
    List<Widget> bodyOnly(List<Widget> all) => [
      for (final w in all)
        bodyBlocks.contains(w) ? w : SelectionContainer.disabled(child: w),
    ];
    return HianaPage(
      title: title,
      showBack: true,
      controller: _scroll,
      wrapList: slug.startsWith('local-')
          ? null
          : (list) => ReaderRegion(controller: _selection, child: list),
      overlays: [
        if (!slug.startsWith('local-'))
          MarkSheet(course: slug, page: page, onAct: markAct),
      ],
      onRefresh: () async {
        ref.invalidate(packageProvider(slug));
        if (pg != null) refreshLesson(ref, slug, pg);
      },
      children: bodyOnly([
        Padding(
          padding: const EdgeInsets.fromLTRB(20, 0, 20, 10),
          child: Text.rich(
            TextSpan(
              children: [
                TextSpan(
                  text: item.kindLabel,
                  style: TextStyle(
                    color: item.isTask ? h.accentText : h.ink,
                    fontWeight: FontWeight.w600,
                  ),
                ),
                TextSpan(text: '  ${item.periods} 课时'),
              ],
            ),
            style: TextStyle(fontSize: 13, color: h.sub),
          ),
        ),
        if (!slug.startsWith('local-')) ...[
          HomeworkEntry(course: slug, item: item.id),
          ExamEntry(course: slug, item: item.id),
        ],
        if (item.pages.length > 1)
          SingleChildScrollView(
            scrollDirection: Axis.horizontal,
            padding: const EdgeInsets.fromLTRB(12, 0, 12, 10),
            child: Row(
              children: [
                for (final p in item.pages)
                  Padding(
                    padding: const EdgeInsets.only(right: 6),
                    child: Pressable(
                      onTap: p.id == page ? () {} : () => go(p.id),
                      child: HxTag(
                        p.title,
                        bg: p.id == page ? h.ink : h.well,
                        fg: p.id == page ? h.bg : h.ink,
                        bold: p.id == page,
                      ),
                    ),
                  ),
              ],
            ),
          ),
        if (pg != null) LessonLangSwitch(page: pg),
        if (body?.valueOrNull?.noEn ?? false) const NoEnglishNote(),
        if (body != null)
          ...body.when(
            loading: () => const [
              Padding(
                padding: EdgeInsets.symmetric(horizontal: 20),
                child: Skeleton(height: 400, radius: 12),
              ),
            ],
            error: (e, _) => [
              Padding(
                padding: const EdgeInsets.symmetric(horizontal: 20),
                child: ErrorCard(
                  error: e,
                  onRetry: () =>
                      refreshLesson(ref, slug, pg!),
                ),
              ),
            ],
            // 正文一块一块放进页面列表（只构建看得到的部分）；第一行标题和页面标题重复
            data: (t) {
              final blocks =
                  MarkdownView(
                    source: t.source.replaceFirst(RegExp(r'^\s*#\s+.*\n'), ''),
                    rows: t.en == null ? null : MarkdownView.bilingual(t.en!, t.source),
                    onLink: (href) => openHref(context, href),
                    // 导入到本机的课只有自己能看到，不能钉问题
                    pins: slug.startsWith('local-')
                        ? null
                        : PinLayer(
                            pins:
                                ref
                                    .watch(pinsProvider('$slug/$page'))
                                    .valueOrNull ??
                                const [],
                            selection: _selection,
                            focusPin: widget.focusPin,
                            focusKey: _focusKey,
                            glow: _glow,
                            onResolved: (ids) {
                              final n = ref.read(
                                unresolvedPinsProvider('$slug/$page').notifier,
                              );
                              final cur = n.state;
                              if (cur == null ||
                                  cur.length != ids.length ||
                                  !cur.containsAll(ids)) {
                                n.state = ids;
                              }
                            },
                            onSelect: select,
                            onMark: (ps) =>
                                ref.read(markMenuProvider.notifier).state = [
                                  for (final p in ps) p.id,
                                ],
                            onOpen: (p) => context.pushPage(
                              PinThreadPage(pinsKey: '$slug/$page', id: p.id),
                            ),
                          ),
                  ).blocks(
                    context,
                    padding: const EdgeInsets.symmetric(horizontal: 20),
                  );
              bodyBlocks.addAll(blocks);
              return blocks;
            },
          ),
        if (item.videos.isNotEmpty ||
            item.links.isNotEmpty ||
            item.submit != null)
          _Resources(item: item),
        // 和网页一致：这一项有 OJ 作业时，不再显示旧的练手题
        if (item.practice.isNotEmpty && lastPage && !hasHomework) ...[
          SectionHead(
            '练手',
            trailing: Text(
              '做对 ${item.practice.where((q) => detail?.solved[item.id]?.contains(q.id) ?? false).length} / ${item.practice.length}',
              style: TextStyle(
                fontSize: 13,
                color: h.sub,
                fontFeatures: kTabular,
              ),
            ),
          ),
          for (var i = 0; i < item.practice.length; i++)
            Padding(
              padding: const EdgeInsets.fromLTRB(12, 0, 12, 12),
              // 长按练手题也能钉问题（位置标记和网页一致：q:题号）
              child: GestureDetector(
                onLongPress: () => pinAt(
                  PinAnchor(
                    key: 'q:${item.practice[i].id}',
                    label: '练手题 ${i + 1}',
                    snippet: item.practice[i].prompt.length > 80
                        ? item.practice[i].prompt.substring(0, 80)
                        : item.practice[i].prompt,
                  ),
                ),
                child: PracticeCard(
                  no: i + 1,
                  q: item.practice[i],
                  solved:
                      detail?.solved[item.id]?.contains(item.practice[i].id) ??
                      false,
                  webUrl:
                      '$kBaseUrl/courses/$slug/learn/$page#q-${item.practice[i].id}',
                  onWebClosed: () {
                    ref.invalidate(courseProvider(slug));
                    refreshLearning(ref);
                  },
                  onSolved: () async {
                    if (!isLocalSlug(slug) && ref.read(isGuestProvider)) return;
                    try {
                      await ref
                          .read(apiProvider)
                          .solvePractice(slug, item.id, item.practice[i].id);
                      ref.invalidate(courseProvider(slug));
                      refreshLearning(ref);
                    } on ApiException {
                      // 记录失败不打扰做题
                    }
                  },
                ),
              ),
            ),
        ],
        if (!slug.startsWith('local-')) PinsSection(course: slug, page: page),
        Padding(
          padding: const EdgeInsets.fromLTRB(12, 8, 12, 0),
          child: HxButton(
            done ? '已完成' : '标记完成',
            kind: done ? HxButtonKind.ghost : HxButtonKind.primary,
            expand: true,
            onTap: toggle,
          ),
        ),
        if (item.practice.isNotEmpty && !lastPage && !hasHomework)
          Padding(
            padding: const EdgeInsets.fromLTRB(12, 8, 12, 0),
            child: HxButton(
              '去练手（${item.practice.length} 题）',
              kind: HxButtonKind.quiet,
              expand: true,
              onTap: () => go(item.pages.last.id),
            ),
          ),
        Padding(
          padding: const EdgeInsets.fromLTRB(12, 10, 12, 0),
          child: Row(
            children: [
              Expanded(
                child: prev == null
                    ? const SizedBox.shrink()
                    : _Pager(
                        label: '上一页',
                        title: prev.$1.id == item.id ? prev.$3 : prev.$1.title,
                        onTap: () => go(prev.$2),
                      ),
              ),
              const SizedBox(width: 10),
              Expanded(
                child: next == null
                    ? const SizedBox.shrink()
                    : _Pager(
                        label: '下一页',
                        title: next.$1.id == item.id ? next.$3 : next.$1.title,
                        end: true,
                        onTap: () => go(next.$2),
                      ),
              ),
            ],
          ),
        ),
        if (detail != null)
          Padding(
            padding: const EdgeInsets.fromLTRB(20, 12, 20, 0),
            child: Text(
              detail.license,
              style: TextStyle(fontSize: 13, color: h.sub),
            ),
          ),
      ]),
    );
  }
}

class _Resources extends StatelessWidget {
  const _Resources({required this.item});
  final CourseItem item;

  @override
  Widget build(BuildContext context) {
    final h = Hx.of(context);
    Widget row(String label, List<CourseLink> links) => Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(label, style: TextStyle(fontSize: 13, color: h.sub)),
          const SizedBox(height: 6),
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: [for (final l in links) _LinkChip(link: l)],
          ),
        ],
      ),
    );
    return Padding(
      padding: const EdgeInsets.fromLTRB(12, 12, 12, 0),
      child: HxCard(
        radius: 22,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            if (item.videos.isNotEmpty) row('视频', item.videos),
            if (item.links.isNotEmpty) row('链接', item.links),
            if (item.submit != null) ...[
              row('正式提交', [item.submit!]),
              Text(
                '这里的练手题只是热身，作业按原课程的要求在那边完成和提交。',
                style: TextStyle(fontSize: 13, height: 1.5, color: h.sub),
              ),
            ],
          ],
        ),
      ),
    );
  }
}

class _LinkChip extends StatelessWidget {
  const _LinkChip({required this.link});
  final CourseLink link;

  @override
  Widget build(BuildContext context) {
    final h = Hx.of(context);
    return Pressable(
      onTap: () =>
          launchUrl(Uri.parse(link.url), mode: LaunchMode.externalApplication),
      semanticLabel: '打开 ${link.label}',
      child: Container(
        height: 34,
        padding: const EdgeInsets.symmetric(horizontal: 12),
        decoration: BoxDecoration(
          color: h.well,
          borderRadius: BorderRadius.circular(12),
        ),
        child: Text(
          link.label,
          style: TextStyle(fontSize: 14, height: 34 / 14, color: h.ink),
        ),
      ),
    );
  }
}

class _Pager extends StatelessWidget {
  const _Pager({
    required this.label,
    required this.title,
    required this.onTap,
    this.end = false,
  });
  final String label;
  final String title;
  final VoidCallback onTap;
  final bool end;

  @override
  Widget build(BuildContext context) {
    final h = Hx.of(context);
    return HxCard(
      onTap: onTap,
      padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
      radius: 14,
      child: Column(
        crossAxisAlignment: end
            ? CrossAxisAlignment.end
            : CrossAxisAlignment.start,
        children: [
          Text(label, style: TextStyle(fontSize: 13, color: h.sub)),
          Text(
            title,
            maxLines: 1,
            overflow: TextOverflow.ellipsis,
            style: TextStyle(
              fontSize: 15,
              fontWeight: FontWeight.w500,
              color: h.ink,
            ),
          ),
        ],
      ),
    );
  }
}
