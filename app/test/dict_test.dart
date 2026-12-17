import 'dart:convert';
import 'dart:io';

import 'package:dio/dio.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hiana_app/data/api_client.dart' show ApiException;
import 'package:hiana_app/data/dict.dart';

/// 假的分片：够覆盖原形、变形跳转、去后缀。真实分片存在时再多测几个。
final _fake = <String, DictShard>{
  're': {
    'recursion': {'w': 'recursion', 'p': 'ri\'k3:ʃn', 't': 'n. 递归', 'r': 5000},
  },
  'we': {
    'went': {'w': 'went', 't': 'v. go 的过去式', 'x': '0:go/1:p'},
  },
  'go': {
    'go': {'w': 'go', 't': 'vi. 去', 'x': 'p:went/d:gone/i:going/3:goes/0:go'},
  },
  'it': {
    'iterator': {'w': 'iterator', 't': 'n. 迭代器'},
  },
  'ru': {
    'running': {'l': 'run'},
    'run': {'w': 'run', 't': 'vi. 跑\nn. 奔跑', 'x': 'p:ran/i:running/d:run/0:run/3:runs'},
  },
  'st': {
    'stop': {'w': 'stop', 't': 'v. 停'},
  },
};

Future<DictShard?> _get(String s) async => _fake[s];

void main() {
  test('规范化与分片', () {
    expect(normalizeWord('  “Recursion,” '), 'recursion');
    expect(normalizeWord('don’t'), "don't");
    expect(shardOf('a'), 'a_');
    expect(shardOf('x-ray'), 'x_');
    expect(shardOf("'tis"), '_t');
  });

  test('能不能查', () {
    expect(isLookupable('lambda'), isTrue);
    expect(isLookupable('take off'), isTrue);
    expect(isLookupable('递归'), isFalse);
    expect(isLookupable('one two three four'), isFalse);
    expect(isLookupable('x = 1'), isFalse);
    expect(isLookupable('"Hello,"'), isTrue);
  });

  test('查词：原形、变形跳转、去后缀', () async {
    expect((await lookupWith('Recursion', _get))?.entry.w, 'recursion');
    final went = await lookupWith('went', _get);
    expect(went?.entry.w, 'went');
    expect(lemmaOf(went!.entry)?.lemma, 'go');
    final running = await lookupWith('running', _get);
    expect(running?.entry.w, 'run');
    expect(running?.formNote, 'run 的现在分词');
    final its = await lookupWith('iterators', _get);
    expect(its?.entry.w, 'iterator');
    expect(its?.formNote, 'iterator 的变形');
    expect((await lookupWith('stopped', _get))?.entry.w, 'stop');
    expect(await lookupWith('qwzxv', _get), isNull);
    expect(await lookupWith('123', _get), isNull);
  });

  test('变形与标签', () {
    expect(
      parseForms('p:ran/i:running/d:run/0:run/3:runs').map((f) => f.label).toList(),
      ['过去式', '现在分词', '过去分词', '第三人称单数'],
    );
    final l = lemmaOf(const DictEntry(w: 'running', x: '0:run/1:i/i:running'));
    expect(l?.lemma, 'run');
    expect(l?.label, '现在分词');
    expect(lemmaOf(const DictEntry(w: 'run', x: '0:run')), isNull);
    expect(tagLabels('cet4 cet6 xx'), ['四级', '六级']);
    final tr = splitTranslation('n. 跑\nvi. 奔跑');
    expect(tr[1].pos, 'vi.');
    expect(tr[1].text, '奔跑');
    expect(splitTranslation('没有词性')[0].pos, '');
    expect(guesses('studies'), contains('study'));
    expect(guesses('stopped'), contains('stop'));
    expect(rankLabel(0), isNull);
    expect(rankLabel(100), '常用');
  });

  test('取语境句子', () {
    const t = 'First sentence. A function is called recursive if it calls itself. Third.';
    final i = t.indexOf('recursive');
    expect(sentenceAround(t, i, i + 9), 'A function is called recursive if it calls itself.');
  });

  test('真实分片（仓库里有 public/dict 时）', () async {
    final dir = Directory('../public/dict');
    if (!dir.existsSync()) return;
    Future<DictShard?> real(String s) async {
      final f = File('${dir.path}/$s.json');
      return f.existsSync() ? (jsonDecode(f.readAsStringSync()) as Map).cast<String, dynamic>() : null;
    }

    expect((await lookupWith('Recursion', real))?.entry.w, 'recursion');
    final went = await lookupWith('went', real);
    expect(lemmaOf(went!.entry)?.lemma, 'go');
    expect((await lookupWith('iterators', real))?.entry.w, 'iterator');
    expect(await lookupWith('qwzxv', real), isNull);
  });

  group('DictService 磁盘缓存与联网', () {
    late Directory dir;
    var gets = <String>[];
    var mode = 'ok';
    late Dio dio;

    setUp(() {
      dir = Directory.systemTemp.createTempSync('dict_svc_');
      gets = [];
      mode = 'ok';
      dio = Dio(BaseOptions(responseType: ResponseType.plain, validateStatus: (_) => true));
      dio.httpClientAdapter = _FakeAdapter((path) {
        gets.add(path);
        return switch (mode) {
          'down' => throw DioException.connectionError(requestOptions: RequestOptions(path: path), reason: 'down'),
          '404' => (404, 'not found'),
          'html' => (200, '<!doctype html><html></html>'),
          _ => (200, jsonEncode({'ab': {'w': 'ab', 't': 'n. 甲'}})),
        };
      });
    });
    tearDown(() => dir.deleteSync(recursive: true));

    DictService svc() => DictService(dio: dio, cacheDir: () async => dir);

    test('联网取到后写进磁盘，第二次不再联网', () async {
      final a = svc();
      expect((await a.getShard('ab'))!['ab'], isNotNull);
      expect(File('${dir.path}/ab.json').existsSync(), isTrue);
      final b = svc(); // 新实例，内存里没有
      expect(await b.getShard('ab'), isNotNull);
      expect(gets.length, 1);
    });

    test('磁盘上的缓存文件坏了：删掉重新联网，不会一直查不到', () async {
      File('${dir.path}/ab.json').writeAsStringSync('{"ab": {"w": ');
      final s = svc();
      expect((await s.getShard('ab'))!['ab'], isNotNull);
      expect(gets.length, 1);
      expect(jsonDecode(File('${dir.path}/ab.json').readAsStringSync()), isA<Map>());
    });

    test('断网：抛出友好的中文提示，不说「词典里没有」，也不缓存失败', () async {
      mode = 'down';
      final s = svc();
      await expectLater(s.getShard('ab'), throwsA(isA<ApiException>()));
      mode = 'ok';
      expect(await s.getShard('ab'), isNotNull); // 网络恢复后能查
    });

    test('服务器没有这片（404）或回成了网页：当作没有，且不写进磁盘', () async {
      mode = '404';
      final s = svc();
      expect(await s.getShard('zz'), isNull);
      mode = 'html';
      expect(await svc().getShard('yy'), isNull);
      expect(File('${dir.path}/yy.json').existsSync(), isFalse);
    });

    test('内存里的分片有上限', () async {
      final s = svc();
      for (var i = 0; i < kMaxShardsInMemory + 5; i++) {
        await s.getShard('a${String.fromCharCode(97 + i)}');
      }
      // 最老的被挤出内存后再取：从磁盘读，不重新联网
      final before = gets.length;
      await s.getShard('aa');
      expect(gets.length, before);
    });
  });
  test('复合词按各部分拼出、-ves 还原', () async {
    final shards = <String, Map<String, dynamic>>{
      'or': {'order': {'w': 'order', 't': 'n. 顺序, 命令'}},
      'hi': {'higher': {'w': 'higher', 't': 'a. 更高的'}},
      'pu': {'pure': {'w': 'pure', 't': 'a. 纯的, 纯粹的'}},
      'wo': {'wolf': {'w': 'wolf', 't': 'n. 狼'}},
    };
    Future<Map<String, dynamic>?> get(String s) async => shards[s];
    final ho = await lookupWith('higher-order', get);
    expect(ho?.entry.t, contains('higher：更高的'));
    expect(ho?.formNote, contains('仅供参考'));
    final np = await lookupWith('non-pure', get);
    expect(np?.entry.t, contains('non-：非，不'));
    expect(await lookupWith('foo-bar', get), isNull);
    expect((await lookupWith('wolves', get))?.entry.w, 'wolf');
  });
}

class _FakeAdapter implements HttpClientAdapter {
  _FakeAdapter(this.handler);
  final (int, String) Function(String path) handler;

  @override
  Future<ResponseBody> fetch(RequestOptions options, Stream<List<int>>? requestStream, Future<void>? cancelFuture) async {
    final (code, body) = handler(options.path);
    return ResponseBody.fromString(body, code, headers: {Headers.contentTypeHeader: ['application/json']});
  }

  @override
  void close({bool force = false}) {}
}
