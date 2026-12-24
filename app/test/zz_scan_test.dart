import 'dart:convert';
import 'dart:io';
import 'package:flutter_test/flutter_test.dart';
import 'package:markdown/markdown.dart' as md;
import 'package:hiana_app/core/md_math.dart';
import 'package:hiana_app/core/md_prepare.dart';
import 'package:hiana_app/core/footnotes.dart';
import 'package:flutter_math_fork/ast.dart';
import 'package:flutter_math_fork/flutter_math.dart' show ParseException;
import 'package:flutter_math_fork/tex.dart';

void main() {
  test('scan', () {
    final S = Platform.environment['SCRATCH']!;
    final want = <String, List<Map>>{};
    for (final l in File('${Platform.environment['FORM']}').readAsLinesSync()) {
      final j = jsonDecode(l) as Map;
      (want[j['file']] ??= []).add(j);
    }
    var diff = 0, n = 0;
    final left = <String, List<String>>{};
    final seen = <String, String?>{};
    for (final d in Directory('/home/user/HIEU-HINA/content/courses').listSync().whereType<Directory>()) for (final f in d.listSync()) if (f.path.endsWith('.md')) want.putIfAbsent(f.path.split('courses/')[1], () => []);
    for (final e in want.entries) {
      final got = <String>[];
      void walk(md.Node x) {
        if (x is md.Text) {
          for (final m in RegExp(r'</?([a-zA-Z][\w-]*)[^>\n]*>|&[a-z]+;|\[\^[^\]]+\]|\*\*|\uE000').allMatches(x.text)) {
            final k = m[1] ?? m[0]!;
            (left[k] ??= []).add('${e.key}: ${x.text.substring((m.start - 30).clamp(0, x.text.length), (m.end + 20).clamp(0, x.text.length)).replaceAll('\n', '⏎')}');
          }
        }
        if (x is md.Element) {
          if (x.tag == kMathTag) got.add('${x.attributes['display']}|${x.attributes['tex']}');
          if (x.tag != 'code') for (final c in x.children ?? const <md.Node>[]) walk(c);
        }
      }
      parseMarkdown(footnotes(File('/home/user/HIEU-HINA/content/courses/${e.key}').readAsStringSync()), prepare: prepareMarkdown).forEach(walk);
      final w = [for (final j in e.value) '${j['display'] ? '1' : ''}|${j['tex']}'];
      n += w.length;
      if (got.join('\n') != w.join('\n')) {
        diff++;
        for (var i = 0; i < w.length || i < got.length; i++) {
          final a = i < w.length ? w[i] : '-', b = i < got.length ? got[i] : '-';
          if (a != b) { if (diff < 40) print('${e.key} #$i\n  web $a\n  app $b'); break; }
        }
      }
      for (final j in e.value) {
        seen.putIfAbsent(j['tex'], () {
          try { SyntaxTree(greenRoot: TexParser(j['tex'], const TexParserSettings(strict: Strict.ignore)).parse()); return null; } catch (x) { return x is ParseException ? x.message : '$x'; }
        });
      }
    }
    print('pages ${want.length} diff $diff formulas $n distinct ${seen.length}');
    for (final l in (left.entries.toList()..sort((a, b) => b.value.length - a.value.length)).take(45)) print('LEFT ${l.value.length} ${l.key} :: ${l.value.first} :: ${l.value[l.value.length ~/ 2]}');
    final fails = <String, List<String>>{};
    for (final e in seen.entries) if (e.value != null) (fails[e.value!.split(' at position')[0].substring(0, e.value!.split(' at position')[0].length.clamp(0, 120))] ??= []).add(e.key);
    print('fail ${fails.values.fold<int>(0, (a, b) => a + b.length)}');
    for (final f in (fails.entries.toList()..sort((a, b) => b.value.length - a.value.length)).take(40)) print('${f.value.length} ${f.key} :: ${f.value.first.replaceAll('\n', ' ')}');
  }, timeout: const Timeout(Duration(minutes: 5)));
}
