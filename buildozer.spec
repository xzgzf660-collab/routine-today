[app]

title = روتيني اليوم
package.name = routinetoday
package.domain = org.routinetoday
source.dir = .
source.include_exts = py,json,kv,png,jpg,jpeg,ttf
version = 1.0.0
requirements = python3,kivy,arabic-reshaper,python-bidi==0.4.2
orientation = portrait
fullscreen = 0

# إعدادات أندرويد
android.minapi = 23
android.api = 33
android.ndk_api = 23
android.archs = arm64-v8a,armeabi-v7a
android.accept_sdk_license = True
android.private_storage = True

# لا نحتاج صلاحيات إضافية في هذه النسخة؛ التذكير يعمل أثناء فتح التطبيق فقط.
# لا تضف صلاحية منبه خلفي قبل تنفيذها واختبارها في نسخة أندرويد أصلية.

[buildozer]
log_level = 2
warn_on_root = 1
