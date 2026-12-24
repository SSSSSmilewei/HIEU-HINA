import 'dart:convert';
import 'dart:io';
import 'package:flutter_test/flutter_test.dart';
import 'package:hiana_app/core/tex.dart';

void main() {
  test('tex', () {
    final seen = <String>{};
    var n = 0, fail = 0, exact = 0, loose = 0, kfail = 0;
    final bad = <String>[];
    final diffs = <String>[];
    final ldiffs = <String>[];
    final z = RegExp('[\u200b\ue020\\s]');
    for (final l in File(Platform.environment['FORM']!).readAsLinesSync()) {
      final j = jsonDecode(l) as Map;
      if (!seen.add('${j['display']}${j['tex']}')) continue;
      n++;
      final f = parseTex(j['tex'], display: j['display']);
      if (f.ast == null) { fail++; bad.add('${j['file']} ${j['ok']} ${j['tex']}'.replaceAll('\n', '⏎')); continue; }
      if (!j['ok']) { kfail++; continue; }
      if (f.text == j['text']) exact++; else if (diffs.length < 4000) diffs.add('${j['tex']}'.replaceAll('\n', ' ') + '\n   web ${jsonEncode(j['text']).replaceAll('\u200b', '␣')}\n   app ${jsonEncode(f.text).replaceAll('\u200b', '␣')}');
      if (f.text.replaceAll(z, '') == j['text'].replaceAll(z, '')) loose++; else if (ldiffs.length < 4000) ldiffs.add('${j['tex']}'.replaceAll('\n', ' ') + '\n   web ${jsonEncode(j['text']).replaceAll('\u200b', '␣')}\n   app ${jsonEncode(f.text).replaceAll('\u200b', '␣')}');
    }
    print('distinct $n fail $fail exact $exact loose $loose (katexfail but app ok $kfail)');
    bad.take(30).forEach(print);
    int by(String a, String b) => a.length - b.length;
    diffs.sort(by); ldiffs.sort(by);
    print('--- loose diffs'); for (var i = 0; i < ldiffs.length && i < 1000; i += (ldiffs.length ~/ 30) + 1) print(ldiffs[i]);
    print('--- exact diffs'); for (var i = 0; i < diffs.length && i < 2000; i += (diffs.length ~/ 40) + 1) print(diffs[i]);
  }, timeout: const Timeout(Duration(minutes: 5)));
}
