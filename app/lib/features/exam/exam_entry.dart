import 'package:flutter/widgets.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../app/page_transition.dart';
import '../../app/tokens.dart';
import '../../data/exam.dart';
import '../../widgets/ui.dart';
import 'exam_page.dart';

/// 讲义页上的「限时测验」入口：这个条目有对应的测验时显示（对照网页 ExamEntry.tsx）。
class ExamEntry extends ConsumerWidget {
  const ExamEntry({super.key, required this.course, required this.item});
  final String course;
  final String item;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final h = Hx.of(context);
    final list = (ref.watch(examsProvider).valueOrNull ?? const <ExamBrief>[]).where(
      (e) => e.course == course && e.item == item,
    );
    return Column(
      children: [
        for (final e in list)
          Padding(
            padding: const EdgeInsets.fromLTRB(12, 0, 12, 12),
            child: HxCard(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Text(
                    e.title,
                    style: TextStyle(fontSize: 16, fontWeight: FontWeight.w700, color: h.ink),
                  ),
                  const SizedBox(height: 6),
                  Text(
                    '限时 ${e.minutes} 分钟，${e.questions} 道题，共 ${scoreText(e.total)} 分，及格线 ${(e.pass * 100).round()}%。'
                    '开始后计时，到时自动交卷；测验期间不能使用 AI 助教。',
                    style: TextStyle(fontSize: 14, height: 1.6, color: h.sub),
                  ),
                  if (e.mine case final m?) ...[
                    const SizedBox(height: 4),
                    Text(
                      '你的最好成绩：${scoreText(m.score)} / ${scoreText(m.max)}（${m.passed ? '及格' : '未及格'}，考过 ${m.attempts} 次）',
                      style: TextStyle(fontSize: 14, height: 1.6, color: h.ink),
                    ),
                  ],
                  const SizedBox(height: 12),
                  HxButton(
                    e.mine == null ? '进入测验' : '查看或重考',
                    height: 42,
                    onTap: () => context.pushPage(ExamPage(id: e.id, title: e.title)),
                  ),
                ],
              ),
            ),
          ),
      ],
    );
  }
}
