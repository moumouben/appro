# دليل بناء MSI - خطوات تفاعلية

## الخطوات المطلوبة

افتح PowerShell أو Command Prompt في مجلد المشروع وقم بتنفيذ الأوامر التالية:

### 1. التحقق من تثبيت الأدوات

```cmd
# التحقق من WiX Toolset
candle.exe -?

# التحقق من PyInstaller  
pip show pyinstaller
```

إذا لم يكن PyInstaller مثبتًا:
```cmd
pip install pyinstaller
```

### 2. بناء التطبيق باستخدام PyInstaller

```cmd
pyinstaller --name "main" --onedir --windowed --icon=icon.ico --add-data "src;src" --add-data "app.db;." main.py
```

**ملاحظة:** هذه الخطوة قد تستغرق عدة دقائق.

### 3. إنشاء ملف الترخيص

```cmd
echo {\rtf1\ansi\deff0 {\fonttbl {\f0 Times New Roman;}} > License.rtf
echo {\colortbl;\red0\green0\blue0;} >> License.rtf  
echo \f0\fs24 >> License.rtf
echo ETUSAT APPROVISIONNEMENT - End User License Agreement\par >> License.rtf
echo \par >> License.rtf
echo Copyright (c) 2025 ETUSAT. All rights reserved.\par >> License.rtf
echo } >> License.rtf
```

### 4. تعديل ملف installer.wxs

قبل الترجمة، تأكد من أن ملف `installer.wxs` يشير إلى المسارات الصحيحة في مجلد `dist\main\`:

- تغيير `Source="dist\main.exe"` إلى `Source="dist\main\main.exe"`
- تغيير `Source="dist\app.db"` إلى `Source="dist\main\app.db"`  
- تحديث مسارات DLL files

### 5. ترجمة ملف WiX

```cmd
candle.exe installer.wxs
```

يجب أن تحصل على ملف `installer.wixobj`

### 6. إنشاء ملف MSI

```cmd
light.exe installer.wixobj -out "ETUSAT_APPROVISIONNEMENT_Setup.msi" -ext WixUIExtension
```

### 7. التنظيف (اختياري)

```cmd
del installer.wixobj
del ETUSAT_APPROVISIONNEMENT_Setup.wixpdb
```

---

## الحل البديل: استخدام WiX بدون PyInstaller

إذا كنت قد قمت بالفعل ببناء التطبيق باستخدام:
```cmd
pyinstaller GestionAppro.spec
```

فقط قم بتحديث `installer.wxs` ليشير إلى `dist\GestionAppro\` بدلاً من `dist\main\`

---

## رسائل الخطأ الشائعة

### "candle.exe not found"
**الحل:** أضف مسار WiX إلى PATH:
```cmd
set PATH=%PATH%;C:\Program Files (x86)\WiX Toolset v3.11\bin
```

### "The system cannot find the file specified"  
**الحل:** تأكد من وجود جميع الملفات المذكورة في `installer.wxs` داخل مجلد `dist\`

### "Unresolved reference to symbol"
**الحل:** تأكد من أن جميع المكونات لها `Id` فريد وأن الـ `Guid` صحيح

---

## النتيجة النهائية

بعد تنفيذ جميع الخطوات بنجاح، ستحصل على:

**`ETUSAT_APPROVISIONNEMENT_Setup.msi`**

يمكن توزيع هذا الملف وتثبيته على أي جهاز Windows 7-11.
