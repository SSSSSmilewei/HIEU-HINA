import 'package:flutter/widgets.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../app/page_transition.dart';
import '../../app/tokens.dart';
import '../../data/api_client.dart';
import '../../data/leave.dart';
import '../../widgets/hx_icons.dart';
import '../../widgets/kit.dart';
import '../../widgets/ui.dart';
import 'leave_form.dart';

/// 「12 月 1 日 周二」或「12 月 1 日 周二 至 12 月 3 日 周四」
String leaveRange(String from, String to) => from == to ? longDay(from) : '${longDay(from)} 至 ${longDay(to)}';

/// 签到页的「请假」一节：申请入口和最近的请假（对照网页 src/client/components/Leave.tsx）。
/// [onCancel] 由页面弹确认框，因为弹窗要放在页面最上层。
class LeaveSection extends ConsumerWidget {
  const LeaveSection({super.key, required this.onCancel});
  final ValueChanged<Leave> onCancel;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final h = Hx.of(context);
    final data = ref.watch(leavesProvider);
    final d = data.valueOrNull;
    final Widget body;
    if (d == null) {
      body = data.hasError
          ? ErrorCard(error: data.error!, onRetry: () => ref.invalidate(leavesProvider))
          : const Skeleton(height: 90, radius: 22);
    } else if (d.leaves.isEmpty) {
      body = const EmptyCard(title: '还没有请假记录', body: '晚自习来不了时，请提前在这里申请，管理员批准后签到表上会显示“已请假”，不算缺勤。');
    } else {
      final list = d.leaves.take(6).toList();
      body = HxCard(
        padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 4),
        child: Column(
          children: [
            for (final l in list) _LeaveRow(l: l, first: l == list.first, onCancel: () => onCancel(l)),
          ],
        ),
      );
    }
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        SectionHead(
          '请假',
          trailing: HxButton(
            '申请请假',
            icon: HxIcon.plus,
            kind: HxButtonKind.soft,
            height: 36,
            hPad: 14,
            enabled: d != null,
            onTap: () {
              if (d != null) context.pushPage(LeaveFormPage(today: d.today, eveningDays: d.eveningDays));
            },
          ),
        ),
        if (d?.onLeaveToday ?? false)
          Padding(
            padding: const EdgeInsets.fromLTRB(12, 0, 12, 10),
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
              decoration: BoxDecoration(color: h.okBg, borderRadius: BorderRadius.circular(14)),
              child: Text(
                '今天的晚自习你已请假，签到表上会显示“已请假”。',
                style: TextStyle(fontSize: 14, height: 1.5, color: h.okInk),
              ),
            ),
          ),
        Padding(padding: const EdgeInsets.symmetric(horizontal: 12), child: body),
      ],
    );
  }
}

class _LeaveRow extends StatelessWidget {
  const _LeaveRow({required this.l, required this.first, required this.onCancel});
  final Leave l;
  final bool first;
  final VoidCallback onCancel;

  @override
  Widget build(BuildContext context) {
    final h = Hx.of(context);
    return Container(
      padding: const EdgeInsets.symmetric(vertical: 12),
      decoration: BoxDecoration(border: first ? null : Border(top: BorderSide(color: h.line))),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  leaveRange(l.from, l.to),
                  style: TextStyle(fontSize: 15, fontWeight: FontWeight.w600, color: h.ink, fontFeatures: kTabular),
                ),
                const SizedBox(height: 2),
                Text(
                  '${l.evenings} 次晚自习 · ${l.reason}',
                  style: TextStyle(fontSize: 13, height: 1.5, color: h.sub),
                ),
                if (l.reply.isNotEmpty)
                  Text(
                    '管理员说明：${l.reply}',
                    style: TextStyle(fontSize: 13, height: 1.5, color: h.ink),
                  ),
                if (l.canCancel)
                  Pressable(
                    onTap: onCancel,
                    semanticLabel: '撤回这条请假',
                    child: Padding(
                      padding: const EdgeInsets.only(top: 8, bottom: 2, right: 24),
                      child: Text(
                        '撤回',
                        style: TextStyle(fontSize: 14, fontWeight: FontWeight.w600, color: h.accentText),
                      ),
                    ),
                  ),
              ],
            ),
          ),
          const SizedBox(width: 10),
          StateTag(l.statusLabel, tone: l.tone),
        ],
      ),
    );
  }
}

/// 撤回的确认框，放在页面的 overlays 里
class LeaveCancelDialog extends ConsumerWidget {
  const LeaveCancelDialog({super.key, required this.leave, required this.onClose});
  final Leave? leave;
  final VoidCallback onClose;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = leave;
    return ConfirmDialog(
      show: l != null,
      title: '撤回这条请假？',
      summary: l == null ? null : '${leaveRange(l.from, l.to)}。撤回后这几天的晚自习要照常签到。',
      okText: '撤回',
      onCancel: onClose,
      onOk: () async {
        onClose();
        if (l == null) return;
        final container = ProviderScope.containerOf(context);
        try {
          await container.read(leaveApiProvider).cancel(l.id);
          container.invalidate(leavesProvider);
          if (context.mounted) showHxToast(context, '请假已撤回');
        } on ApiException catch (e) {
          if (context.mounted) showHxToast(context, e.message, error: true);
        }
      },
    );
  }
}
