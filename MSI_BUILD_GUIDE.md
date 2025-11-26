# دليل بناء MSI المُحدَّث ✅

## تم إصلاح المشاكل!

تم إنشاء **3 حلول** لبناء ملف MSI:

---

## الحل 1: السكريبت المُحسَّن (الموصى به) ⭐

### [`build_msi_auto.bat`](file:///c:/Users/INFORMATICIEN_ETUS/Desktop/appro/build_msi_auto.bat)

هذا هو الحل **الأوتوماتيكي بالكامل** باستخدام أداة Heat من WiX.

**المميزات:**
- ✅ يجمع **جميع** الملفات تلقائياً من مجلد `dist\main\`
- ✅ لا حاجة لتحديث قائمة الملفات يدوياً
- ✅ يتعامل مع جميع DLLs والتبعيات
- ✅ أسرع وأسهل

**الاستخدام:**
```cmd
cd c:\Users\INFORMATICIEN_ETUS\Desktop\appro
build_msi_auto.bat
```

**الخطوات:**
1. التحقق من WiX و PyInstaller
2. بناء التطبيق → `dist\main\`
3. استخدام Heat لجمع جميع الملفات
4. ترجمة WiX
5. إنشاء MSI

**الملفات المستخدمة:**
- `installer_auto.wxs` - ملف WiX الرئيسي
- يتم إنشاء `harvested_files.wxs` تلقائياً

---

## الحل 2: السكريبت المُصلح

### [`build_msi.bat`](file:///c:/Users/INFORMATICIEN_ETUS/Desktop/appro/build_msi.bat)

النسخة المُحسنة من السكريبت الأصلي.

**التحسينات:**
- ✅ تم تصحيح اسم PyInstaller إلى `main`
- ✅ مسارات صحيحة: `dist\main\`
- ✅ معالجة أفضل للأخطاء
- ✅ رسائل واضحة

**الاستخدام:**
```cmd
cd c:\Users\INFORMATICIEN_ETUS\Desktop\appro
build_msi.bat
```

**ملاحظة:** يتطلب تعديل `installer.wxs` لتضمين جميع الملفات يدوياً.

---

## الحل 3: ملف WiX مبسط

### [`installer_simple.wxs`](file:///c:/Users/INFORMATICIEN_ETUS/Desktop/appro/installer_simple.wxs)

ملف WiX مبسط للبناء اليدوي.

**الاستخدام اليدوي:**
```cmd
# 1. بناء التطبيق
pyinstaller --name "main" --onedir --windowed --icon=icon.ico --add-data "src;src" --add-data "app.db;." main.py

# 2. ترجمة WiX
candle.exe installer_simple.wxs -out installer_simple.wixobj

# 3. إنشاء MSI
light.exe installer_simple.wixobj -out "ETUSAT_Setup.msi" -ext WixUIExtension -sval
```

---

## الاختلافات الرئيسية

| الميزة | build_msi_auto.bat | build_msi.bat | يدوي |
|--------|-------------------|---------------|------|
| سهولة الاستخدام | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐ |
| التجميع التلقائي | ✅ نعم | ❌ لا | ❌ لا |
| الجهد المطلوب | منخفض | متوسط | عالي |
| الموصى به | **نعم** | للمتقدمين | للاختبار |

---

## التوصية النهائية 🎯

**استخدم:** [`build_msi_auto.bat`](file:///c:/Users/INFORMATICIEN_ETUS/Desktop/appro/build_msi_auto.bat)

```cmd
cd c:\Users\INFORMATICIEN_ETUS\Desktop\appro
build_msi_auto.bat
```

سيقوم بكل شيء تلقائياً وينتج:
**`ETUSAT_APPROVISIONNEMENT_Setup.msi`**

---

## استكشاف الأخطاء

### "Heat.exe not found"
Heat.exe جزء من WiX Toolset. تأكد من تثبيت WiX كاملاً.

### "PyInstaller build failed"
```cmd
pip install --upgrade pyinstaller
```

### "Path too long" errors
قم بتقليل طول مسار المشروع أو استخدم Windows 10+.

### "Permission denied"
قم بتشغيل Command Prompt كـ Administrator.

---

## الملفات المُنتجة

بعد نجاح البناء:
- ✅ `ETUSAT_APPROVISIONNEMENT_Setup.msi` - الملف القابل للتوزيع
- ✅ `dist\main\` - مجلد التطبيق المُجمع
- ✅ `License.rtf` - ملف الترخيص

---

## التوزيع

يمكنك الآن توزيع ملف `.msi` على:
- ✅ Windows 7 SP1+ (64-bit)
- ✅ Windows 8/8.1
- ✅ Windows 10
- ✅ Windows 11

**التنصيب:**
- واجهة رسومية: Double-click
- صامت: `msiexec /i ETUSAT_APPROVISIONNEMENT_Setup.msi /qn`
- مع log: `msiexec /i ETUSAT_APPROVISIONNEMENT_Setup.msi /l*v install.log`
