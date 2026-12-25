import 'dart:convert';

import 'package:file_picker/file_picker.dart';
import 'package:image_picker/image_picker.dart';

import 'platform.dart';

/// 签到拍照。手机上只开相机、不给相册入口（防止交旧照片）；
/// 桌面端没有相机接口，改为从文件里选一张图片（图片原样上传，不压缩）。
/// 返回 base64；用户取消返回 null。
Future<String?> capturePhotoBase64() async {
  if (hasCamera) {
    final x = await ImagePicker().pickImage(
      source: ImageSource.camera,
      preferredCameraDevice: CameraDevice.rear,
      maxWidth: 1280,
      maxHeight: 1280,
      imageQuality: 70,
    );
    if (x == null) return null;
    return base64Encode(await x.readAsBytes());
  }
  return pickImageFileBase64();
}

/// 选一张图片（后台公告插图、请假的证明材料；桌面端签到也用它）。
/// 手机上按 [maxWidth]、[quality] 压缩；桌面端不压缩，超过 [maxBytes] 就报错。
Future<String?> pickImageFileBase64({int maxBytes = 8 * 1024 * 1024, double maxWidth = 1600, int quality = 85}) async {
  if (hasCamera) {
    // 手机：相册选图并压缩（最长边 1600、质量 85）
    final x = await ImagePicker().pickImage(
      source: ImageSource.gallery,
      maxWidth: maxWidth,
      imageQuality: quality,
    );
    return x == null ? null : base64Encode(await x.readAsBytes());
  }
  final r = await FilePicker.platform.pickFiles(
    type: FileType.image,
    withData: true,
  );
  final bytes = r?.files.firstOrNull?.bytes;
  if (bytes == null) return null;
  if (bytes.length > maxBytes) {
    throw const FormatException('图片超过 8 MB，换一张小一点的');
  }
  return base64Encode(bytes);
}
