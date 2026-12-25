import 'package:flutter/services.dart';
import 'package:flutter/widgets.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../app/tokens.dart';
import '../../data/api_client.dart';
import '../../data/models.dart';
import '../../data/providers.dart';
import '../../data/token_store.dart';
import '../../widgets/ui.dart';

/// 讲义的显示语言，和网页一致：中文、英文、对照（上英下中）。选择记在本机，对所有课程生效。
enum LessonLang {
  zh('中文'),
  en('英文'),
  both('对照');

  const LessonLang(this.label);
  final String label;
}

const _key = 'hiana_content_lang';

/// 上次的选择，main() 里先读好
LessonLang initialLessonLang = LessonLang.zh;

Future<void> loadLessonLang([TokenStore? store]) async {
  try {
    final v = await (store ?? TokenStore()).readKey(_key);
    initialLessonLang = LessonLang.values.asNameMap()[v] ?? LessonLang.zh;
  } catch (_) {}
}

class LessonLangController extends Notifier<LessonLang> {
  @override
  LessonLang build() => initialLessonLang;

  void set(LessonLang v) {
    state = v;
    TokenStore().writeKey(_key, v.name).catchError((_) {});
  }
}

final lessonLangProvider = NotifierProvider<LessonLangController, LessonLang>(LessonLangController.new);

/// 一页讲义要显示的内容。[en] 只在「对照」时有；[noEn] 表示选了英文或对照，但这一页没有英文版
class LessonText {
  const LessonText(this.source, {this.en, this.noEn = false});
  final String source;
  final String? en;
  final bool noEn;
}

/// 按选择的语言取正文。包里自带的正文直接用，否则取 /learn/课程/页.md 和 页.en.md。
AsyncValue<LessonText> watchLesson(WidgetRef ref, String slug, LessonRef pg) {
  AsyncValue<String> body(String? inPackage, String page) =>
      inPackage != null ? AsyncValue.data(inPackage) : ref.watch(lessonProvider('$slug/$page'));

  final lang = ref.watch(lessonLangProvider);
  if (lang == LessonLang.zh) return body(pg.body, pg.id).whenData(LessonText.new);
  final en = pg.hasEn
      ? body(pg.bodyEn, '${pg.id}.en')
      : const AsyncValue<String>.error(ApiException('没有这一页', status: 404), StackTrace.empty);
  if (en.hasError) {
    final e = en.error;
    // 静态站找不到文件时返回网页首页，lesson() 认成「没有这一页」；断网这类错误照常报
    if (e is ApiException && e.status == null) return AsyncValue.error(e, en.stackTrace!);
    return body(pg.body, pg.id).whenData((zh) => LessonText(zh, noEn: true));
  }
  if (lang == LessonLang.en) return en.whenData(LessonText.new);
  final zh = body(pg.body, pg.id);
  if (zh.hasError) return AsyncValue.error(zh.error!, zh.stackTrace!);
  if (!zh.hasValue || !en.hasValue) return const AsyncValue.loading();
  return AsyncValue.data(LessonText(zh.requireValue, en: en.requireValue));
}

void refreshLesson(WidgetRef ref, String slug, LessonRef pg) {
  ref.invalidate(lessonProvider('$slug/${pg.id}'));
  ref.invalidate(lessonProvider('$slug/${pg.id}.en'));
}

/// 正文上方的三档切换；这一页没有英文版时不显示
class LessonLangSwitch extends ConsumerWidget {
  const LessonLangSwitch({super.key, required this.page});
  final LessonRef page;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    if (!page.hasEn) return const SizedBox.shrink();
    return Padding(
      padding: const EdgeInsets.fromLTRB(12, 0, 12, 12),
      child: Semantics(
        label: '讲义语言',
        child: HxSeg<LessonLang>(
          options: [for (final l in LessonLang.values) (l, l.label)],
          value: ref.watch(lessonLangProvider),
          onChanged: (v) {
            HapticFeedback.selectionClick();
            ref.read(lessonLangProvider.notifier).set(v);
          },
        ),
      ),
    );
  }
}

/// 「这一页没有英文版」的提示
class NoEnglishNote extends StatelessWidget {
  const NoEnglishNote({super.key});

  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.fromLTRB(20, 0, 20, 10),
    child: Text('这一页没有英文版，显示的是中文。', style: TextStyle(fontSize: 13, color: Hx.of(context).sub)),
  );
}
