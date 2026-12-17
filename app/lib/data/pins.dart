/// 蓝色钉子：钉在讲义某一段上的问题（格式见网站 src/worker/api/pins.ts）。
/// App 里能看、回复、点“我也想问”、标已解决；长按讲义的一段钉新问题。
library;

class PinMessage {
  const PinMessage({
    required this.id,
    required this.author,
    required this.agent,
    required this.mine,
    required this.body,
    required this.createdAt,
  });
  final int id;
  final String author;
  final bool agent;
  final bool mine;
  final String body;
  final int createdAt;

  factory PinMessage.fromJson(Map<String, dynamic> j) => PinMessage(
    id: (j['id'] as num).toInt(),
    author: j['author'] as String? ?? '',
    agent: j['agent'] == true,
    mine: j['mine'] == true,
    body: j['body'] as String? ?? '',
    createdAt: (j['createdAt'] as num? ?? 0).toInt(),
  );
}

class Pin {
  const Pin({
    required this.id,
    required this.anchorLabel,
    this.anchorKey = '',
    this.snippet,
    required this.status,
    required this.createdAt,
    required this.author,
    required this.mine,
    required this.answered,
    required this.votes,
    required this.voted,
    required this.messages,
    this.kind = 'question',
    this.isPublic = true,
    this.startOff,
    this.endOff,
    this.quote,
    this.prefix,
    this.suffix,
    this.color,
    this.style,
  });
  final String id;
  final String? anchorLabel;
  final String anchorKey;
  final String? snippet;
  final String status; // open | resolved
  final int createdAt;
  final String author;
  final bool mine;
  final bool answered;
  final int votes;
  final bool voted;
  final List<PinMessage> messages;

  /// question 讨论；note 划线或想法
  final String kind;
  final bool isPublic;

  /// 区间划线：偏移相对 [anchorKey] 那一块的文字；点状旧钉子这几项都是 null
  final int? startOff;
  final int? endOff;
  final String? quote;
  final String? prefix;
  final String? suffix;

  /// yellow green blue pink purple
  final String? color;

  /// marker wavy line
  final String? style;

  bool get resolved => status == 'resolved';
  bool get isNote => kind == 'note';
  bool get isRange => (quote ?? '').isNotEmpty && startOff != null;

  /// 这颗钉子叫什么：讨论 / 想法 / 划线（点状旧钉子的笔记叫标记）
  String get kindLabel {
    if (!isNote) return '讨论';
    if (messages.isNotEmpty) return '想法';
    return isRange ? '划线' : '标记';
  }

  factory Pin.fromJson(Map<String, dynamic> j) => Pin(
    id: j['id'] as String,
    anchorLabel: j['anchorLabel'] as String?,
    anchorKey: j['anchorKey'] as String? ?? '',
    snippet: j['snippet'] as String?,
    status: j['status'] as String? ?? 'open',
    createdAt: (j['createdAt'] as num? ?? 0).toInt(),
    author: j['author'] as String? ?? '',
    mine: j['mine'] == true,
    answered: j['answered'] == true,
    votes: (j['votes'] as num? ?? 0).toInt(),
    voted: j['voted'] == true,
    messages: (j['messages'] as List? ?? const [])
        .map((e) => PinMessage.fromJson(e as Map<String, dynamic>))
        .toList(),
    kind: j['kind'] as String? ?? 'question',
    isPublic: j['isPublic'] != false,
    startOff: (j['startOff'] as num?)?.toInt(),
    endOff: (j['endOff'] as num?)?.toInt(),
    quote: j['quote'] as String?,
    prefix: j['prefix'] as String?,
    suffix: j['suffix'] as String?,
    color: j['color'] as String?,
    style: j['style'] as String?,
  );
}
