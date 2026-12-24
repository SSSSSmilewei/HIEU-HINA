import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'api_client.dart';
import 'providers.dart';

/// 晚自习请假：规则与网页 src/shared/leave.ts 一致，接口在 src/worker/api/leaves.ts。

const kMaxLeaveSpan = 31;
const kLeaveAheadDays = 60;
const kLeaveReasonMax = 300;

/// 服务端对证明材料的限制（base64 字符数）
const kLeavePhotoMax = 1000000;

class Leave {
  const Leave({
    required this.id,
    required this.from,
    required this.to,
    required this.evenings,
    required this.reason,
    required this.status,
    required this.reply,
    required this.canCancel,
    this.photo,
  });
  final String id;
  final String from;
  final String to;
  final int evenings;
  final String reason;
  final String status; // pending | approved | rejected | cancelled
  final String reply;
  final bool canCancel;
  final String? photo;

  String get statusLabel => switch (status) {
    'approved' => '已批准',
    'rejected' => '已驳回',
    'cancelled' => '已撤回',
    _ => '待审批',
  };

  String get tone => switch (status) {
    'approved' => 'ok',
    'rejected' => 'bad',
    'cancelled' => 'muted',
    _ => 'accent',
  };

  factory Leave.fromJson(Map<String, dynamic> j) => Leave(
    id: j['id'] as String,
    from: j['from'] as String,
    to: j['to'] as String,
    evenings: (j['evenings'] as num?)?.toInt() ?? 0,
    reason: j['reason'] as String? ?? '',
    status: j['status'] as String? ?? 'pending',
    reply: j['reply'] as String? ?? '',
    canCancel: j['canCancel'] == true,
    photo: j['photo'] as String?,
  );
}

class MyLeaves {
  const MyLeaves({required this.today, required this.eveningDays, required this.leaves});
  final String today;
  final List<int> eveningDays; // 1 是周一，7 是周日
  final List<Leave> leaves;

  /// 今天的晚自习是否已请假
  bool get onLeaveToday =>
      leaves.any((l) => l.status == 'approved' && l.from.compareTo(today) <= 0 && today.compareTo(l.to) <= 0);

  factory MyLeaves.fromJson(Map<String, dynamic> j) => MyLeaves(
    today: j['today'] as String,
    eveningDays: [for (final d in j['eveningDays'] as List? ?? const []) (d as num).toInt()],
    leaves: [for (final l in j['leaves'] as List? ?? const []) Leave.fromJson(l as Map<String, dynamic>)],
  );
}

String addDays(String day, int n) =>
    DateTime.parse('${day}T00:00:00Z').add(Duration(days: n)).toIso8601String().substring(0, 10);

/// 检查申请的日期范围，不合规时返回给同学看的说明
String? checkLeaveRange(String from, String to, String today, List<int> eveningDays) {
  if (to.compareTo(from) < 0) return '结束日期不能早于开始日期';
  if (addDays(from, kMaxLeaveSpan - 1).compareTo(to) < 0) return '一次最多请 $kMaxLeaveSpan 天，时间更长的请分几次申请';
  if (from.compareTo(today) < 0) return '不能为已经过去的日期请假，请从今天或以后的日期开始';
  if (to.compareTo(addDays(today, kLeaveAheadDays)) > 0) return '最多提前 $kLeaveAheadDays 天申请';
  for (var d = from; d.compareTo(to) <= 0; d = addDays(d, 1)) {
    if (eveningDays.contains(DateTime.parse('${d}T00:00:00Z').weekday)) return null;
  }
  return '这段时间里没有晚自习，不用请假';
}

class LeaveApi {
  const LeaveApi(this._api);
  final ApiClient _api;

  Future<MyLeaves> mine() async => MyLeaves.fromJson(await _api.send('GET', '/api/leaves'));

  Future<void> submit({required String from, required String to, required String reason, String? photo}) => _api.send(
    'POST',
    '/api/leaves',
    body: {'from': from, 'to': to, 'reason': reason, if (photo != null) 'photo': photo},
  );

  Future<void> cancel(String id) => _api.send('POST', '/api/leaves/$id/cancel');
}

final leaveApiProvider = Provider((ref) => LeaveApi(ref.watch(apiProvider)));

final leavesProvider = FutureProvider.autoDispose<MyLeaves>((ref) {
  ref.watch(sessionProvider.select((s) => s.valueOrNull?.member?.id));
  return ref.watch(leaveApiProvider).mine();
});
