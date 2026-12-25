import 'package:flutter/widgets.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../app/hiana_page.dart';
import '../../app/tokens.dart';
import '../../data/homework.dart';
import '../../widgets/kit.dart';
import '../../widgets/ui.dart';

/// 一次提交的判题结果：总评、逐个用例、提交的代码。隐藏用例只有结果，没有数据。
class SubmissionPage extends ConsumerWidget {
  const SubmissionPage({super.key, required this.id});
  final String id;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final h = Hx.of(context);
    final data = ref.watch(submissionProvider(id));
    return HianaPage(
      title: '判题结果',
      showBack: true,
      children: data.when(
        loading: () => const [
          Padding(
            padding: EdgeInsets.symmetric(horizontal: 12),
            child: Skeleton(height: 320, radius: 22),
          ),
        ],
        error: (e, _) => [
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 12),
            child: ErrorCard(error: e, onRetry: () => ref.invalidate(submissionProvider(id))),
          ),
        ],
        data: (d) {
          final s = d.brief;
          return [
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 12),
              child: HxCard(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    Text(
                      verdictText(s.verdict),
                      style: TextStyle(fontSize: 26, fontWeight: FontWeight.w700, color: s.ok ? h.okInk : h.badInk),
                    ),
                    const SizedBox(height: 6),
                    Text(
                      '通过 ${s.passed} / ${s.total} 个用例 · ${s.timeMs} 毫秒 · ${(s.memoryKb / 1024).toStringAsFixed(1)} MB\n${dayTime(s.createdAt)} 提交',
                      style: TextStyle(fontSize: 14, height: 1.6, color: h.sub, fontFeatures: kTabular),
                    ),
                    if (d.message?.isNotEmpty ?? false) ...[
                      const SizedBox(height: 12),
                      _Block('判题信息', d.message!),
                    ],
                  ],
                ),
              ),
            ),
            if (d.cases.isNotEmpty) const SectionHead('测试用例'),
            for (final c in d.cases)
              Padding(
                padding: const EdgeInsets.fromLTRB(12, 0, 12, 10),
                child: HxCard(
                  padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      Row(
                        children: [
                          Expanded(
                            child: Text(
                              '用例 ${c.index}${c.hidden ? '（隐藏）' : ''}',
                              style: TextStyle(fontSize: 15, fontWeight: FontWeight.w600, color: h.ink),
                            ),
                          ),
                          StateTag(verdictText(c.verdict), tone: c.verdict == 'AC' ? 'ok' : 'bad'),
                        ],
                      ),
                      if (c.hidden)
                        Padding(
                          padding: const EdgeInsets.only(top: 6),
                          child: Text('隐藏用例不显示具体数据。', style: TextStyle(fontSize: 13, color: h.sub)),
                        )
                      else
                        for (final (label, text) in [
                          ('输入', c.input),
                          ('期望输出', c.expected),
                          ('实际输出', c.actual),
                          ('说明', c.message),
                        ])
                          if (text != null && text.trim().isNotEmpty)
                            Padding(padding: const EdgeInsets.only(top: 10), child: _Block(label, text)),
                    ],
                  ),
                ),
              ),
            if (d.cases.length < s.total)
              FootNote('后面 ${s.total - d.cases.length} 个用例没有运行：遇到第一个错误就停止。'),
            if (d.files.isNotEmpty) const SectionHead('提交的代码'),
            for (final MapEntry(:key, :value) in d.files.entries)
              Padding(
                padding: const EdgeInsets.fromLTRB(12, 0, 12, 10),
                child: HxCard(child: _Block(key, value)),
              ),
          ];
        },
      ),
    );
  }
}

/// 等宽文字块：长行可以横向滚动
class _Block extends StatelessWidget {
  const _Block(this.label, this.text);
  final String label;
  final String text;

  @override
  Widget build(BuildContext context) {
    final h = Hx.of(context);
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Text(label, style: TextStyle(fontSize: 13, color: h.sub)),
        const SizedBox(height: 4),
        Container(
          decoration: BoxDecoration(color: h.well, borderRadius: BorderRadius.circular(12)),
          child: SingleChildScrollView(
            scrollDirection: Axis.horizontal,
            padding: const EdgeInsets.fromLTRB(12, 10, 12, 10),
            child: Text(
              text.trimRight(),
              style: TextStyle(fontSize: 13, height: 1.5, color: h.ink, fontFamily: h.mono),
            ),
          ),
        ),
      ],
    );
  }
}
