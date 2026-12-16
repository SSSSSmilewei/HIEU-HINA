/// 查词：src/shared/dict.ts 的 Dart 照抄版（规则见 docs/annotations.md 3.3）。
/// 词典是网站上的静态分片 `<base>/dict/<分片>.json`；这里负责取分片：先内存、再磁盘缓存、最后联网，
/// 查过的分片落在 App 支持目录的 dict/ 下，之后断网也能查。
library;

import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:dio/dio.dart';
import 'package:path_provider/path_provider.dart';

import 'api_client.dart' show ApiException, kBaseUrl;

/// 词条。字段含义见 src/shared/dict.ts 的 DictEntry。
class DictEntry {
  const DictEntry({
    required this.w,
    this.p,
    this.t = '',
    this.d,
    this.g,
    this.x,
    this.r,
  });

  /// 原词（保留大小写）
  final String w;

  /// 音标
  final String? p;

  /// 中文释义，\n 分行
  final String t;

  /// 英文释义，\n 分行
  final String? d;

  /// 考试标签，空格分隔
  final String? g;

  /// ECDICT 变形串
  final String? x;

  /// 词频排名，越小越常见
  final int? r;

  factory DictEntry.fromJson(Map<String, dynamic> j) => DictEntry(
    w: j['w'] as String? ?? '',
    p: j['p'] as String?,
    t: j['t'] as String? ?? '',
    d: j['d'] as String?,
    g: j['g'] as String?,
    x: j['x'] as String?,
    r: (j['r'] as num?)?.toInt(),
  );
}

/// 分片：小写词 → 词条（Map 带 `w`）或变形跳转（Map 带 `l`）。
typedef DictShard = Map<String, dynamic>;

/// 取分片的函数：测试里直接给假的
typedef ShardGetter = Future<DictShard?> Function(String shard);

/// 查词结果。[formNote] 是用户查的是变形时的说明，比如“go 的过去式”。
class Lookup {
  const Lookup({required this.query, required this.entry, this.formNote});
  final String query;
  final DictEntry entry;
  final String? formNote;
}

/// 规范化：去掉两端标点和空白，压缩中间空白，弯引号换直引号，转小写
String normalizeWord(String raw) {
  var s = raw
      .replaceAll(RegExp('[‘’ʼ]'), "'")
      .replaceAll(RegExp('[‐-—]'), '-')
      .replaceAll(RegExp(r'\s+'), ' ')
      .trim();
  s = s.replaceAll(RegExp(r'^[^A-Za-z]+|[^A-Za-z]+$'), '');
  return s.toLowerCase();
}

/// 选中的文字是不是能查的英文：1–3 个英文单词，总长不超过 48
bool isLookupable(String raw) {
  final core = raw.trim().replaceAll(
    RegExp('^[\\s"\'“”‘’(\\[{<«]+|[\\s"\'“”‘’)\\]}>».,;:!?…]+\$'),
    '',
  );
  if (!RegExp('^[A-Za-z‘’\'\\- ]+\$').hasMatch(core)) return false;
  final w = normalizeWord(raw);
  return w.isNotEmpty &&
      w.length <= 48 &&
      RegExp(r"^[a-z][a-z'-]*( [a-z][a-z'-]*){0,2}$").hasMatch(w);
}

/// 分片名：小写词的前两个字符，a-z 以外记 _，不足补 _
String shardOf(String key) {
  final chars = key.runes.take(2).map(String.fromCharCode);
  final s = chars.map((c) => c.codeUnitAt(0) >= 97 && c.codeUnitAt(0) <= 122 && c.length == 1 ? c : '_').join();
  return s.padRight(2, '_');
}

const _formLabel = {
  'p': '过去式',
  'd': '过去分词',
  'i': '现在分词',
  '3': '第三人称单数',
  's': '复数',
  'r': '比较级',
  't': '最高级',
};

class DictForm {
  const DictForm(this.label, this.word, this.kind);
  final String label;
  final String word;
  final String kind;
}

/// 变形串拆开，不含 0（原形）和 1（变形类型）
List<DictForm> parseForms(String? x) {
  if (x == null || x.isEmpty) return const [];
  final out = <DictForm>[];
  for (final part in x.split('/')) {
    final i = part.indexOf(':');
    if (i < 0) continue;
    final k = part.substring(0, i);
    final v = part.substring(i + 1);
    final label = _formLabel[k];
    if (label != null && v.isNotEmpty) out.add(DictForm(label, v, k));
  }
  return out;
}

/// 这个词条本身是不是另一个词的变形，比如 running → run 的现在分词
({String lemma, String label})? lemmaOf(DictEntry entry) {
  final x = entry.x;
  if (x == null || x.isEmpty) return null;
  var lemma = '';
  var kinds = '';
  for (final part in x.split('/')) {
    if (part.startsWith('0:')) lemma = part.substring(2);
    if (part.startsWith('1:')) kinds = part.substring(2);
  }
  if (lemma.isEmpty || lemma.toLowerCase() == entry.w.toLowerCase()) return null;
  final label = kinds.split('').map((k) => _formLabel[k]).whereType<String>().join('、');
  return (lemma: lemma, label: label.isEmpty ? '变形' : label);
}

const _tagLabel = {
  'zk': '中考',
  'gk': '高考',
  'cet4': '四级',
  'cet6': '六级',
  'ky': '考研',
  'toefl': '托福',
  'ielts': '雅思',
  'gre': 'GRE',
};

List<String> tagLabels(String? g) => (g ?? '')
    .split(RegExp(r'\s+'))
    .map((t) => _tagLabel[t])
    .whereType<String>()
    .toList();

/// 按词频给一个难度说明
String? rankLabel(int? r) {
  if (r == null || r == 0) return null;
  if (r <= 2000) return '常用';
  if (r <= 8000) return '较常用';
  if (r <= 20000) return '较少见';
  return '少见';
}

/// 中文释义拆成 (词性, 释义)
List<({String pos, String text})> splitTranslation(String t) {
  final re = RegExp(r'^([a-z]+\.|\[[^\]]+\])\s*(.*)$');
  return [
    for (final line in t.split('\n').map((l) => l.trim()).where((l) => l.isNotEmpty))
      if (re.firstMatch(line) case final m?)
        (pos: m.group(1)!, text: m.group(2)!)
      else
        (pos: '', text: line),
  ];
}

/// 词条的第一行中文释义，列表里用
String firstMeaning(DictEntry e) =>
    e.t.split('\n').map((s) => s.trim()).firstWhere((s) => s.isNotEmpty, orElse: () => '');

/// 在分片里查一个词：原样 → 变形跳转 → 去常见后缀猜原形。
Future<Lookup?> lookupWith(String raw, ShardGetter get) async {
  final query = normalizeWord(raw);
  if (query.isEmpty) return null;

  Future<({DictEntry entry, String? via})?> find(String key) async {
    final shard = await get(shardOf(key));
    final hit = shard?[key];
    if (hit is! Map) return null;
    final m = hit.cast<String, dynamic>();
    if (m.containsKey('l')) {
      final l = m['l'] as String;
      final target = (await get(shardOf(l)))?[l];
      if (target is Map && !target.containsKey('l')) {
        return (entry: DictEntry.fromJson(target.cast<String, dynamic>()), via: l);
      }
      return null;
    }
    return (entry: DictEntry.fromJson(m), via: null);
  }

  final direct = await find(query);
  if (direct != null) {
    if (direct.via != null) {
      return Lookup(query: query, entry: direct.entry, formNote: _formNoteFor(query, direct.entry));
    }
    return Lookup(query: query, entry: direct.entry);
  }
  for (final guess in guesses(query)) {
    final hit = await find(guess);
    if (hit != null) {
      return Lookup(
        query: query,
        entry: hit.entry,
        formNote: _formNoteFor(query, hit.entry) ?? '${hit.entry.w} 的变形',
      );
    }
  }
  // 连字符复合词（higher-order、non-pure）：词典里没有就按各部分拼出释义（同 src/shared/dict.ts）
  if (query.contains('-')) {
    final parts = query.split('-').where((p) => p.isNotEmpty).toList();
    if (parts.length >= 2 && parts.length <= 4) {
      final lines = <String>[];
      for (final part in parts) {
        final pre = _prefixMeaning[part];
        if (pre != null) {
          lines.add('$part-：$pre');
          continue;
        }
        final hit = part.length > 1 ? await lookupWith(part, get) : null;
        if (hit == null) return null;
        lines.add('$part：${_shortMeaning(hit.entry.t)}');
      }
      return Lookup(query: query, entry: DictEntry(w: query, t: lines.join('\n')), formNote: '复合词，按各部分拼出，仅供参考');
    }
  }
  return null;
}

/// 复合词里常见的前缀（词典里的单字释义不合适，单独给）
const _prefixMeaning = <String, String>{
  'pre': '预先，之前',
  'non': '非，不',
  're': '重新，再',
  'sub': '子，次，下',
  'multi': '多',
  'self': '自己，自我',
  'co': '共同，协同',
  'un': '不，未',
  'anti': '反，抗',
  'semi': '半',
  'inter': '相互，之间',
  'over': '过度，超过',
  'under': '不足，在下',
  'out': '向外，超出',
  'mid': '中间',
  'post': '之后',
  'cross': '交叉，跨',
  'meta': '元，关于自身的',
  'de': '去除，相反',
  'mis': '错误地',
};

/// 释义第一条的前两个义项，去掉词性标记
String _shortMeaning(String t) {
  final tr = splitTranslation(t);
  final first = tr.isNotEmpty ? tr.first.text : t;
  final s = first.split(RegExp(r'[,，;；]')).take(2).join('，').replaceAll(RegExp(r'\s+'), ' ').trim();
  return s.length > 24 ? s.substring(0, 24) : s;
}

String? _formNoteFor(String query, DictEntry entry) {
  final f = parseForms(entry.x).where((x) => x.word.toLowerCase() == query).toList();
  if (f.isEmpty) return null;
  return '${entry.w} 的${f.map((x) => x.label).toSet().join('、')}';
}

/// 去后缀猜原形
List<String> guesses(String w) {
  final out = <String>[];
  void add(String s) {
    if (s.length > 1 && s != w && !out.contains(s)) out.add(s);
  }

  String cut(int n) => w.substring(0, w.length - n);
  if (w.endsWith("'s")) add(cut(2));
  if (w.endsWith("s'")) add(cut(1));
  if (w.endsWith('ies')) add('${cut(3)}y');
  if (w.endsWith('ves')) {
    add('${cut(3)}f');
    add('${cut(3)}fe');
  }
  if (w.endsWith('es')) add(cut(2));
  if (w.endsWith('s')) add(cut(1));
  if (w.endsWith('ied')) add('${cut(3)}y');
  if (w.endsWith('ed')) {
    add(cut(2));
    add(cut(1));
    if (RegExp(r'(.)\1ed$').hasMatch(w)) add(cut(3));
  }
  if (w.endsWith('ing')) {
    add(cut(3));
    add('${cut(3)}e');
    if (RegExp(r'(.)\1ing$').hasMatch(w)) add(cut(4));
  }
  if (w.endsWith('ly')) add(cut(2));
  if (w.contains('-')) add(w.replaceAll('-', ''));
  return out;
}

/// 从一段文字里取出包含选中词的那一句（加生词时存作语境），最长 300 字。偏移是 UTF-16 下标。
String sentenceAround(String text, int start, int end) {
  final stops = RegExp(r'[.!?。！？\n]');
  var a = start;
  while (a > 0 && !stops.hasMatch(text[a - 1])) {
    a--;
  }
  var b = end;
  while (b < text.length && !stops.hasMatch(text[b])) {
    b++;
  }
  if (b < text.length) b++;
  var s = text.substring(a, b).replaceAll(RegExp(r'\s+'), ' ').trim();
  if (s.length > 300) {
    final mid = start - a;
    final from = mid - 150 < 0 ? 0 : mid - 150;
    final to = from + 280 > s.length ? s.length : from + 280;
    s = '…${s.substring(from, to)}…';
  }
  return s;
}

/// 词表索引
class WordList {
  const WordList({
    required this.id,
    required this.title,
    required this.desc,
    required this.count,
    required this.group,
    this.course,
  });
  final String id;
  final String title;
  final String desc;
  final int count;

  /// exam 考试词汇 / course 课程词汇
  final String group;
  final String? course;

  factory WordList.fromJson(Map<String, dynamic> j) => WordList(
    id: j['id'] as String,
    title: j['title'] as String? ?? j['id'] as String,
    desc: j['desc'] as String? ?? '',
    count: (j['count'] as num? ?? 0).toInt(),
    group: j['group'] as String? ?? 'exam',
    course: j['course'] as String?,
  );
}

/// 内存里最多留几片分片（每片几十到五百 KB，解码后更大；词表页一屏 100 个词会碰到几十片）
const kMaxShardsInMemory = 12;

/// 同时最多几个联网取文件（词表页一次排出上百个词，不限制会把连接占满）
const kMaxDictFetches = 4;

/// 取分片和词表：内存缓存（有上限）+ 磁盘缓存。词典文件很少变，磁盘上有就直接用；
/// 磁盘上的文件坏了（写到一半断电、被别的程序改过）就删掉重新联网取。
/// 联网失败抛 [ApiException]（友好的中文），不当成「词典里没有」；服务器明确说没有（404）才是没有。
class DictService {
  DictService({Dio? dio, Future<Directory?> Function()? cacheDir})
    : _dio = dio ?? Dio(BaseOptions(
        baseUrl: kBaseUrl,
        connectTimeout: const Duration(seconds: 10),
        receiveTimeout: const Duration(seconds: 30),
        responseType: ResponseType.plain,
        validateStatus: (_) => true,
      )),
      _cacheDir = cacheDir ?? _defaultCacheDir;

  final Dio _dio;
  final Future<Directory?> Function() _cacheDir;

  /// 最近用过的分片（插入顺序 = 用的先后，最老的在最前）
  final _shards = <String, DictShard>{};

  /// 服务器上没有的分片（404 或内容不是词典）：这次运行里不再去问
  final _absent = <String>{};
  final _inflight = <String, Future<DictShard?>>{};
  final _looked = <String, Lookup?>{};
  Future<List<WordList>>? _lists;
  final _listCache = <String, Future<List<String>>>{};
  int _fetching = 0;
  final _fetchQueue = <Completer<void>>[];

  static Future<Directory?> _defaultCacheDir() async {
    try {
      final base = await getApplicationSupportDirectory();
      final dir = Directory('${base.path}${Platform.pathSeparator}dict');
      if (!await dir.exists()) await dir.create(recursive: true);
      return dir;
    } catch (_) {
      return null; // 没有存储（测试、受限环境）就只用内存
    }
  }

  Future<File?> _file(String relative) async {
    final dir = await _cacheDir();
    if (dir == null) return null;
    return File('${dir.path}${Platform.pathSeparator}$relative');
  }

  Future<void> _acquire() async {
    if (_fetching < kMaxDictFetches) {
      _fetching++;
      return;
    }
    final c = Completer<void>();
    _fetchQueue.add(c);
    await c.future; // 释放的人把名额直接交给我们
  }

  void _release() {
    if (_fetchQueue.isNotEmpty) {
      _fetchQueue.removeAt(0).complete();
    } else {
      _fetching--;
    }
  }

  /// 取原文并确认能解析：磁盘有就用磁盘（坏了删掉），否则联网并写进磁盘。
  /// 返回 null 表示服务器上没有；联网失败抛 [ApiException]。
  Future<T?> _json<T>(String path, String cacheName, T Function(Object? json) parse) async {
    final f = await _file(cacheName);
    try {
      if (f != null && await f.exists()) {
        return parse(jsonDecode(await f.readAsString()));
      }
    } catch (_) {
      try {
        await f?.delete(); // 缓存文件坏了：删掉，下面重新取
      } catch (_) {}
    }
    await _acquire();
    final String text;
    try {
      final res = await _dio.get<String>(path);
      final status = res.statusCode ?? 0;
      if (status == 404) return null;
      if (status != 200 || res.data == null) {
        throw const ApiException('词典服务暂时不可用，稍后再试');
      }
      text = res.data!;
    } on DioException catch (e) {
      throw ApiException(
        e.type == DioExceptionType.connectionTimeout || e.type == DioExceptionType.receiveTimeout
            ? '连接超时，检查一下网络后再试'
            : '连不上服务器，检查一下网络后再试',
      );
    } finally {
      _release();
    }
    final T value;
    try {
      value = parse(jsonDecode(text));
    } catch (_) {
      return null; // 内容不是词典（比如网站把不存在的文件回成了首页）：当作没有，也不写进磁盘
    }
    try {
      // 先写临时文件再改名：写到一半断电不会留下半个文件
      final tmp = f == null ? null : File('${f.path}.tmp');
      if (f != null && tmp != null) {
        await f.parent.create(recursive: true);
        await tmp.writeAsString(text, flush: true);
        await tmp.rename(f.path);
      }
    } catch (_) {}
    return value;
  }

  Future<DictShard?> getShard(String name) {
    final hit = _shards.remove(name);
    if (hit != null) {
      _shards[name] = hit; // 移到最近使用
      return Future.value(hit);
    }
    if (_absent.contains(name)) return Future.value(null);
    return _inflight[name] ??= _loadShard(name).whenComplete(() {
      _inflight.remove(name); // 注意不能把 remove 的返回值（Future 本身）交给 whenComplete，会自己等自己
    });
  }

  Future<DictShard?> _loadShard(String name) async {
    // 联网失败会抛出，不缓存，下次再试
    final data = await _json<DictShard>(
      '/dict/$name.json',
      '$name.json',
      (j) => (j as Map).cast<String, dynamic>(),
    );
    if (data == null) {
      _absent.add(name);
      return null;
    }
    _shards[name] = data;
    while (_shards.length > kMaxShardsInMemory) {
      _shards.remove(_shards.keys.first);
    }
    return data;
  }

  /// 查一个英文词（含变形还原）；查不到返回 null，联网失败抛 [ApiException]
  Future<Lookup?> lookup(String word) => lookupWith(word, getShard);

  Lookup? lookupCached(String word) => _looked[normalizeWord(word)];
  bool hasLooked(String word) => _looked.containsKey(normalizeWord(word));

  Future<Lookup?> lookupMemo(String word) async {
    final k = normalizeWord(word);
    if (_looked.containsKey(k)) return _looked[k];
    final r = await lookup(word);
    if (r != null) {
      if (_looked.length >= 3000) _looked.remove(_looked.keys.first);
      _looked[k] = r;
    }
    return r;
  }

  Future<List<WordList>> lists() => _lists ??= _loadLists().catchError((Object e) {
    _lists = null; // 失败不缓存，下次再试
    throw e;
  });

  Future<List<WordList>> _loadLists() async {
    final r = await _json<List<WordList>>(
      '/dict/lists/index.json',
      'lists/index.json',
      (j) => [for (final x in j as List) WordList.fromJson((x as Map).cast<String, dynamic>())],
    );
    if (r == null) throw const ApiException('词表没有找到', status: 404);
    return r;
  }

  Future<List<String>> list(String id) {
    return _listCache[id] ??= (() async {
      final r = await _json<List<String>>(
        '/dict/lists/${Uri.encodeComponent(id)}.json',
        'lists/${Uri.encodeComponent(id)}.json',
        (j) => (j as List).cast<String>(),
      );
      if (r == null) throw const ApiException('词表没有找到', status: 404);
      return r;
    })().catchError((Object e) {
      _listCache.remove(id);
      throw e;
    });
  }
}
