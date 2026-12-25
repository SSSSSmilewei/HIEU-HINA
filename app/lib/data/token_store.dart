import 'dart:convert';
import 'dart:io';

import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:path_provider/path_provider.dart';

/// 登录令牌和少量本地设置。
/// 令牌存在 Android Keystore / iOS Keychain / macOS Keychain / Windows 凭据加密存储 / Linux libsecret 里。
///
/// Linux 上要有桌面钥匙串服务（gnome-keyring、KWallet 等，D-Bus 名字 org.freedesktop.secrets）。
/// 没有时（精简桌面、容器、远程会话）flutter_secure_storage 的 Linux 插件会在 C++ 里直接抛异常，
/// 整个进程崩溃，Dart 的 try/catch 接不住，所以必须在调用插件之前先探测。
/// 探测不到钥匙串就退回到应用支持目录里的一个 JSON 文件（权限 600，不加密）。
/// 只在 Linux 上这样做；其他平台保持原样，出错照常抛出。
class TokenStore {
  TokenStore([FlutterSecureStorage? storage])
    : _storage = storage ?? const FlutterSecureStorage();

  final FlutterSecureStorage _storage;
  static const _tokenKey = 'hiana_token';
  static const _themeKey = 'hiana_theme';

  String? _token;
  bool _loaded = false;

  /// 钥匙串不可用时改用文件（只在 Linux 置位）。
  bool? _useFileCache;

  /// 探测 D-Bus 会话总线上有没有钥匙串服务（正在运行，或可被自动拉起）。
  /// 用 gdbus（glib 自带，桌面系统基本都有）；命令不存在或报错一律当作没有。
  static Future<bool> _linuxKeyringAvailable() async {
    Future<String> call(String method, [List<String> args = const []]) async {
      final r = await Process.run('gdbus', [
        'call',
        '--session',
        '--dest',
        'org.freedesktop.DBus',
        '--object-path',
        '/org/freedesktop/DBus',
        '--method',
        'org.freedesktop.DBus.$method',
        ...args,
      ]);
      if (r.exitCode != 0) return '';
      return r.stdout.toString();
    }

    try {
      if ((await call('NameHasOwner', ['org.freedesktop.secrets'])).contains('true')) {
        return true;
      }
      return (await call('ListActivatableNames')).contains('org.freedesktop.secrets');
    } catch (_) {
      return false;
    }
  }

  Future<File> _file() async {
    final dir = await getApplicationSupportDirectory();
    await dir.create(recursive: true);
    return File('${dir.path}/hiana_secure.json');
  }

  Future<Map<String, dynamic>> _readAll() async {
    try {
      final f = await _file();
      if (!await f.exists()) return {};
      final m = jsonDecode(await f.readAsString());
      return m is Map<String, dynamic> ? m : {};
    } catch (_) {
      return {};
    }
  }

  /// 文件兜底的读改写排队做：令牌、外观、划线偏好几乎同时写时，不会互相覆盖。
  /// 必须是 static：外观、讲义语言、登录各自新建 TokenStore，写的却是同一个文件
  static Future<void> _fileQueue = Future.value();

  Future<void> _update(Map<String, dynamic> Function(Map<String, dynamic>) change) {
    final next = _fileQueue.then((_) async {
      final f = await _file();
      final m = change(await _readAll());
      // 先写临时文件（权限 600）再改名：写到一半断电不会把令牌文件写坏
      final tmp = File('${f.path}.tmp');
      if (!await tmp.exists()) await tmp.create();
      try {
        await Process.run('chmod', ['600', tmp.path]);
      } catch (_) {}
      await tmp.writeAsString(jsonEncode(m), flush: true);
      await tmp.rename(f.path);
    });
    _fileQueue = next.catchError((Object _) {});
    return next;
  }

  /// 读写走钥匙串；Linux 上没有钥匙串服务就走文件。
  Future<T> _guard<T>(
    Future<T> Function() secure,
    Future<T> Function() file,
  ) async {
    // flutter test 在假时钟里跑，Process.run 永远等不到结果；测试里插件被模拟，不用探测（FLUTTER_TEST 由 flutter test 设置）
    if (Platform.isLinux && !Platform.environment.containsKey('FLUTTER_TEST')) {
      _useFileCache ??= !await _linuxKeyringAvailable();
      if (_useFileCache!) return file();
    }
    try {
      return await secure();
    } catch (_) {
      if (!Platform.isLinux) rethrow;
      // 钥匙串被锁住或用户拒绝解锁等 Dart 层能看到的错误，同样退到文件
      _useFileCache = true;
      return file();
    }
  }

  Future<String?> _get(String key) => _guard(
    () => _storage.read(key: key),
    () async => (await _readAll())[key] as String?,
  );

  Future<void> _put(String key, String value) => _guard(
    () => _storage.write(key: key, value: value),
    () => _update((m) => {...m, key: value}),
  );

  Future<void> _del(String key) => _guard(
    () => _storage.delete(key: key),
    () => _update((m) => {...m}..remove(key)),
  );

  /// 内存里有就直接用，免得每个请求都读一次钥匙串。
  Future<String?> read() async {
    if (!_loaded) {
      try {
        _token = await _get(_tokenKey);
      } catch (_) {
        // 钥匙串读不出来（系统升级、备份还原后密钥失效）：当作没登录，让用户重新登录，别让每个请求都失败
        _token = null;
      }
      _loaded = true;
    }
    return _token;
  }

  Future<void> save(String token) async {
    _token = token;
    _loaded = true;
    await _put(_tokenKey, token);
  }

  Future<void> clear() async {
    _token = null;
    _loaded = true;
    await _del(_tokenKey);
  }

  /// 通用键值读写（外观设置也存这里，同样享受 Linux 的文件兜底）
  Future<String?> readKey(String key) => _get(key);
  Future<void> writeKey(String key, String value) => _put(key, value);

  Future<String?> readTheme() => _get(_themeKey);
  Future<void> saveTheme(String value) => _put(_themeKey, value);
}
