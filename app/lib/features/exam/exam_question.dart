import 'package:flutter/services.dart';
import 'package:flutter/widgets.dart';
import 'package:flutter_miuix/miuix.dart';

import '../../app/tokens.dart';
import '../../data/exam.dart';
import '../../widgets/hx_icons.dart';
import '../../widgets/kit.dart';
import '../../widgets/markdown_view.dart';
import '../../widgets/ui.dart';

/// 测验里的一道题。[active] 时可以作答；交卷后标出对错、标准答案和讲解。
class ExamQuestionCard extends StatelessWidget {
  const ExamQuestionCard({
    super.key,
    required this.q,
    required this.value,
    required this.field,
    required this.active,
    required this.result,
    required this.onChanged,
    required this.onLink,
  });
  final ExamQuestion q;
  final Object? value;
  final TextEditingController? field;
  final bool active;
  final ({num got, num points, String note})? result;
  final ValueChanged<Object?> onChanged;
  final ValueChanged<String> onLink;

  void _pick(int i) {
    HapticFeedback.selectionClick();
    if (q.type == 'choice') {
      onChanged(i);
      return;
    }
    final cur = [for (final x in value as List? ?? const []) (x as num).toInt()];
    onChanged(cur.contains(i) ? ([...cur]..remove(i)) : [...cur, i]);
  }

  @override
  Widget build(BuildContext context) {
    final h = Hx.of(context);
    final v = value;
    final r = result;
    final kind = switch (q.type) {
      'choice' => '单选',
      'multi' => q.pick == null ? '多选' : '多选，选 ${q.pick} 项',
      'code' => '代码',
      _ => '填空',
    };
    return Padding(
      padding: const EdgeInsets.fromLTRB(12, 0, 12, 12),
      child: HxCard(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Row(
              children: [
                Expanded(
                  child: Text(
                    '${q.id} · $kind · ${scoreText(q.points)} 分',
                    style: TextStyle(fontSize: 13, color: h.sub, fontFeatures: kTabular),
                  ),
                ),
                if (r != null)
                  StateTag(
                    '得 ${scoreText(r.got)} 分',
                    tone: r.got >= r.points
                        ? 'ok'
                        : r.got > 0
                        ? 'accent'
                        : 'bad',
                  ),
              ],
            ),
            const SizedBox(height: 10),
            MarkdownView(source: q.prompt, onLink: onLink),
            if (q.choices.isNotEmpty) const SizedBox(height: 10),
            for (var i = 0; i < q.choices.length; i++)
              _Choice(
                text: q.choices[i],
                multi: q.type == 'multi',
                on: v is num ? v == i : v is List && v.any((x) => x == i),
                correct: active || r == null ? null : q.correct.contains(i),
                onTap: active ? () => _pick(i) : null,
              ),
            if (field != null) ...[
              const SizedBox(height: 10),
              MiuixTextField(
                controller: field,
                label: q.type == 'code'
                    ? '在这里写代码'
                    : q.multiline
                    ? '每行写一行显示的内容'
                    : '你的答案',
                useLabelAsPlaceholder: true,
                singleLine: q.type == 'text' && !q.multiline,
                minLines: q.type == 'code'
                    ? 10
                    : q.multiline
                    ? 4
                    : null,
                maxLines: q.type == 'code'
                    ? 24
                    : q.multiline
                    ? 10
                    : null,
                keyboardType: q.type == 'code' || q.multiline ? TextInputType.multiline : TextInputType.text,
                textStyle: TextStyle(fontSize: 15, height: 1.5, color: h.ink, fontFamily: h.mono),
                readOnly: !active,
                onChanged: onChanged,
              ),
            ],
            if (!active && r != null) ...[
              if (r.note.isNotEmpty)
                Padding(
                  padding: const EdgeInsets.only(top: 10),
                  child: Text(r.note, style: TextStyle(fontSize: 13, height: 1.5, color: h.sub)),
                ),
              if (q.accept.isNotEmpty) ...[
                const SizedBox(height: 12),
                Text('标准答案', style: TextStyle(fontSize: 13, color: h.sub)),
                const SizedBox(height: 4),
                Text(
                  q.accept.first,
                  style: TextStyle(fontSize: 15, height: 1.5, color: h.ink, fontFamily: h.mono),
                ),
              ],
              if (q.explain.isNotEmpty) ...[
                const SizedBox(height: 12),
                Container(
                  padding: const EdgeInsets.fromLTRB(14, 10, 14, 10),
                  decoration: BoxDecoration(color: h.well, borderRadius: BorderRadius.circular(14)),
                  child: MarkdownView(source: q.explain, onLink: onLink),
                ),
              ],
            ],
          ],
        ),
      ),
    );
  }
}

/// 选项里有公式或行内代码时按 Markdown 显示，否则按等宽原样显示（和网页一致）
final _rich = RegExp(r'\$|\\\(|`|\\\[');

class _Choice extends StatelessWidget {
  const _Choice({required this.text, required this.multi, required this.on, required this.correct, required this.onTap});
  final String text;
  final bool multi;
  final bool on;

  /// 交卷后这一项是不是正确答案；作答时为 null
  final bool? correct;
  final VoidCallback? onTap;

  /// 交卷后不再包一层可点的壳：禁用状态会变淡，影响核对答案
  Widget _tappable(Widget child) => onTap == null ? child : Pressable(onTap: onTap!, scale: 0.99, child: child);

  @override
  Widget build(BuildContext context) {
    final h = Hx.of(context);
    final wrong = on && correct == false;
    final edge = correct ?? false
        ? h.okInk
        : wrong
        ? h.badInk
        : on
        ? h.accent
        : h.line;
    final fill = correct ?? false
        ? h.okBg
        : wrong
        ? h.badBg
        : on
        ? h.tint
        : null;
    final style = TextStyle(fontSize: 15, height: 1.5, color: h.ink);
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Semantics(
        checked: on,
        child: _tappable(
          Container(
            padding: const EdgeInsets.fromLTRB(12, 10, 12, 10),
            decoration: BoxDecoration(
              color: fill,
              borderRadius: BorderRadius.circular(14),
              border: Border.all(color: edge),
            ),
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Container(
                  width: 20,
                  height: 20,
                  margin: const EdgeInsets.only(top: 1),
                  alignment: Alignment.center,
                  decoration: BoxDecoration(
                    color: on ? (wrong ? h.badInk : h.cta) : null,
                    borderRadius: BorderRadius.circular(multi ? 6 : 10),
                    border: Border.all(color: on ? (wrong ? h.badInk : h.cta) : h.lineStrong, width: 1.5),
                  ),
                  child: on
                      ? HxIconView(
                          wrong ? HxIcon.close : HxIcon.check,
                          size: 12,
                          color: wrong ? h.surface : h.ctaInk,
                        )
                      : null,
                ),
                const SizedBox(width: 10),
                Expanded(
                  child: _rich.hasMatch(text)
                      ? InlineMarkdown(text, style: style)
                      : Text(text, style: style.copyWith(fontFamily: h.mono)),
                ),
                if (correct ?? false)
                  Padding(
                    padding: const EdgeInsets.only(left: 8, top: 1),
                    child: Text('正确答案', style: TextStyle(fontSize: 12, height: 1.7, color: h.okInk)),
                  ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
