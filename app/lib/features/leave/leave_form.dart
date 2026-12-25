import 'package:flutter/services.dart';
import 'package:flutter/widgets.dart';
import 'package:flutter_miuix/miuix.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../app/hiana_page.dart';
import '../../app/tokens.dart';
import '../../data/api_client.dart';
import '../../data/leave.dart';
import '../../data/photo.dart';
import '../../widgets/kit.dart';
import '../../widgets/ui.dart';

/// 申请晚自习请假：起止日期、原因、选填的证明材料。
class LeaveFormPage extends ConsumerStatefulWidget {
  const LeaveFormPage({super.key, required this.today, required this.eveningDays});
  final String today;
  final List<int> eveningDays;

  @override
  ConsumerState<LeaveFormPage> createState() => _LeaveFormPageState();
}

class _LeaveFormPageState extends ConsumerState<LeaveFormPage> {
  late String _from = _nextEvening();
  late String _to = _from;
  final _reason = TextEditingController();
  String? _photo;
  String? _error;
  bool _busy = false;

  /// 默认选最近的一个晚自习日
  String _nextEvening() {
    for (var i = 0; i < 7; i++) {
      final d = addDays(widget.today, i);
      if (checkLeaveRange(d, d, widget.today, widget.eveningDays) == null) return d;
    }
    return widget.today;
  }

  @override
  void dispose() {
    _reason.dispose();
    super.dispose();
  }

  Future<void> _pick() async {
    try {
      final p = await pickImageFileBase64(maxBytes: 740 * 1024, maxWidth: 1200, quality: 70);
      if (p == null || !mounted) return;
      if (p.length > kLeavePhotoMax) {
        setState(() => _error = '图片太大，请换一张小一些的图片或截图');
        return;
      }
      setState(() {
        _photo = p;
        _error = null;
      });
    } on FormatException {
      if (mounted) setState(() => _error = '图片超过 740 KB，请换一张小一些的图片或截图');
    } on PlatformException {
      if (mounted) setState(() => _error = '无法读取这张图片，请换一张');
    }
  }

  Future<void> _submit() async {
    final reason = _reason.text.trim();
    final error =
        checkLeaveRange(_from, _to, widget.today, widget.eveningDays) ??
        (reason.length < 2
            ? '请写明请假原因'
            : reason.length > kLeaveReasonMax
            ? '请假原因最多 $kLeaveReasonMax 字'
            : null);
    if (error != null) {
      setState(() => _error = error);
      return;
    }
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      await ref.read(leaveApiProvider).submit(from: _from, to: _to, reason: reason, photo: _photo);
      if (!mounted) return;
      ref.invalidate(leavesProvider);
      showHxToast(context, '请假申请已提交，等待管理员审批');
      Navigator.of(context).pop();
    } on ApiException catch (e) {
      if (mounted) {
        setState(() {
          _error = e.message;
          _busy = false;
        });
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final h = Hx.of(context);
    final range = checkLeaveRange(_from, _to, widget.today, widget.eveningDays);
    Widget label(String t, [String? hint]) => Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Text.rich(
        TextSpan(
          text: t,
          children: [
            if (hint != null)
              TextSpan(
                text: '  $hint',
                style: TextStyle(fontWeight: FontWeight.w400, color: h.sub),
              ),
          ],
        ),
        style: TextStyle(fontSize: 14, fontWeight: FontWeight.w600, color: h.ink),
      ),
    );
    return HianaPage(
      title: '申请请假',
      showBack: true,
      children: [
        Padding(
          padding: const EdgeInsets.fromLTRB(24, 0, 24, 12),
          child: Text(
            '管理员批准后，签到表上这几天会显示“已请假”，不算缺勤。',
            style: TextStyle(fontSize: 14, height: 1.5, color: h.sub),
          ),
        ),
        Padding(
          padding: const EdgeInsets.symmetric(horizontal: 12),
          child: HxCard(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Row(
                  children: [
                    Expanded(
                      child: _DayWheel(
                        title: '开始日期',
                        today: widget.today,
                        value: _from,
                        onChanged: (d) => setState(() {
                          _from = d;
                          if (d.compareTo(_to) > 0) _to = d;
                          _error = null;
                        }),
                      ),
                    ),
                    const SizedBox(width: 12),
                    Expanded(
                      child: _DayWheel(
                        title: '结束日期',
                        today: widget.today,
                        value: _to,
                        onChanged: (d) => setState(() {
                          _to = d;
                          _error = null;
                        }),
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 10),
                Text(
                  '${range ?? '这段时间里的每一次晚自习都会算作请假'}。请假要在晚自习之前申请，不能为已经过去的日期补请。',
                  style: TextStyle(fontSize: 13, height: 1.5, color: range == null ? h.sub : h.badInk),
                ),
                const SizedBox(height: 18),
                label('请假原因'),
                MiuixTextField(
                  controller: _reason,
                  label: '例如：身体不适，已去校医院就诊',
                  useLabelAsPlaceholder: true,
                  minLines: 3,
                  maxLines: 6,
                ),
                const SizedBox(height: 18),
                label('证明材料', '选填，例如病历或活动通知的照片'),
                Row(
                  children: [
                    HxButton(
                      _photo == null ? '选择图片' : '更换图片',
                      kind: HxButtonKind.soft,
                      height: 40,
                      onTap: _pick,
                    ),
                    if (_photo != null) ...[
                      const SizedBox(width: 10),
                      const StateTag('已选择 1 张', tone: 'ok'),
                      const SizedBox(width: 6),
                      HxButton(
                        '移除',
                        kind: HxButtonKind.quiet,
                        height: 40,
                        hPad: 10,
                        onTap: () => setState(() => _photo = null),
                      ),
                    ],
                  ],
                ),
                if (_error != null) ...[
                  const SizedBox(height: 14),
                  Text(_error!, style: TextStyle(fontSize: 14, height: 1.5, color: h.badInk)),
                ],
                const SizedBox(height: 18),
                HxButton('提交申请', expand: true, busy: _busy, enabled: !_busy, onTap: _submit),
              ],
            ),
          ),
        ),
      ],
    );
  }
}

/// 上下滚动选日期：从今天到 60 天以后
class _DayWheel extends StatelessWidget {
  const _DayWheel({required this.title, required this.today, required this.value, required this.onChanged});
  final String title;
  final String today;
  final String value;
  final ValueChanged<String> onChanged;

  @override
  Widget build(BuildContext context) {
    final h = Hx.of(context);
    return Column(
      children: [
        Text(title, style: TextStyle(fontSize: 13, color: h.sub)),
        const SizedBox(height: 4),
        MiuixNumberPicker(
          value: daysBetween(today, value),
          max: kLeaveAheadDays,
          visibleItemCount: 3,
          itemHeight: 38,
          textStyle: const TextStyle(fontSize: 16, fontFeatures: kTabular),
          label: (i) => i == 0 ? '今天' : longDay(addDays(today, i)),
          onValueChanged: (i) => onChanged(addDays(today, i)),
        ),
      ],
    );
  }
}
