import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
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
}
