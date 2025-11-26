# 📦 Setup Installer Creation Guide
# دليل إنشاء ملف التثبيت

![Version](https://img.shields.io/badge/version-2.0-blue)
![Platform](https://img.shields.io/badge/platform-Windows-lightgrey)
![License](https://img.shields.io/badge/license-MIT-green)

---

## 🎯 Quick Start | البداية السريعة

### English
1. Download and install [Inno Setup](https://jrsoftware.org/isdl.php)
2. Double-click `build_setup.bat`
3. Wait 5-10 minutes
4. Find your installer at: `installer_output\etusat_approvisionnement_setup_v2.1.0.exe`

### العربية
1. حمّل وثبّت [Inno Setup](https://jrsoftware.org/isdl.php)
2. انقر نقراً مزدوجاً على `build_setup.bat`
3. انتظر 5-10 دقائق
4. ستجد ملف التثبيت في: `installer_output\etusat_approvisionnement_setup_v2.1.0.exe`

---

## 📋 Prerequisites | المتطلبات

| Requirement | Version | Download Link |
|------------|---------|---------------|
| Python | 3.8+ | [python.org](https://www.python.org/downloads/) |
| Inno Setup | 6.x | [jrsoftware.org](https://jrsoftware.org/isdl.php) |
| PyInstaller | Latest | `pip install pyinstaller` |

---

## 🚀 Build Process | عملية البناء

### Automated Build | البناء الآلي

Simply run | ببساطة شغّل:
```bash
build_setup.bat
```

This will automatically | سيقوم تلقائياً بـ:
- ✅ Install dependencies | تثبيت المتطلبات
- ✅ Build executable | بناء الملف التنفيذي
- ✅ Create installer | إنشاء ملف التثبيت

### Manual Build | البناء اليدوي

```bash
# Step 1: Install dependencies
pip install -r requirements.txt
pip install pyinstaller

# Step 2: Build executable
pyinstaller etusat_setup.spec

# Step 3: Create installer (requires Inno Setup)
"C:\Program Files (x86)\Inno Setup 6\ISCC.exe" etusat_installer.iss
```

---

## 📂 Output Files | الملفات الناتجة

### 1. Executable | الملف التنفيذي
```
📁 dist\etusat_approvisionnement.exe
💾 Size: ~150-200 MB
✅ Standalone - no installation needed
✅ مستقل - لا يحتاج تثبيت
```

### 2. Setup Installer | ملف التثبيت
```
📁 installer_output\etusat_approvisionnement_setup_v2.1.0.exe
💾 Size: ~150-200 MB
✅ Professional Windows installer
✅ ملف تثبيت احترافي لويندوز
```

---

## 💻 Installation on Target Computers | التثبيت على الأجهزة المستهدفة

### Method 1: Using Setup Installer (Recommended) | الطريقة 1: استخدام ملف التثبيت (موصى به)

1. **Copy** the setup file to target computer
   **انسخ** ملف التثبيت إلى الجهاز المستهدف

2. **Double-click** the setup file
   **انقر نقراً مزدوجاً** على ملف التثبيت

3. **Follow** the installation wizard
   **اتبع** معالج التثبيت

4. **Default installation path** | المسار الافتراضي:
   ```
   C:\Program Files\etusat approvisionnement
   ```

5. **After installation** | بعد التثبيت:
   - ✅ Desktop shortcut created | اختصار على سطح المكتب
   - ✅ Start menu entry added | إضافة إلى قائمة ابدأ
   - ✅ Can uninstall from Control Panel | يمكن إلغاء التثبيت من لوحة التحكم

### Method 2: Using Executable Directly | الطريقة 2: استخدام الملف التنفيذي مباشرة

1. Copy `etusat_approvisionnement.exe` to any folder
   انسخ `etusat_approvisionnement.exe` إلى أي مجلد

2. Run it directly - no installation needed
   شغّله مباشرة - لا يحتاج تثبيت

---

## 🎨 Installer Features | ميزات ملف التثبيت

| Feature | Description |
|---------|-------------|
| 🎯 Auto Install to C: | Automatically installs to Program Files |
| 🔗 Shortcuts | Creates desktop and start menu shortcuts |
| 📁 Folder Structure | Creates all required folders (backups, archives) |
| 🗃️ Database | Initializes SQLite database |
| 🔐 Registry | Registers in Windows for proper uninstall |
| 🌍 Multi-language | Supports English, French, Arabic |
| ❌ Uninstaller | Clean uninstall from Control Panel |

---

## 📊 System Requirements | متطلبات النظام

### Minimum | الحد الأدنى
- Windows 7 or later | ويندوز 7 أو أحدث
- 2 GB RAM
- 500 MB free disk space | مساحة فارغة
- Screen resolution: 1024x768 | دقة الشاشة

### Recommended | الموصى به
- Windows 10/11
- 4 GB RAM
- 1 GB free disk space | مساحة فارغة
- Screen resolution: 1920x1080 | دقة الشاشة

---

## 🔧 Troubleshooting | استكشاف الأخطاء

### Problem: Inno Setup not found
**Solution:**
```bash
# Verify Inno Setup is installed at:
C:\Program Files (x86)\Inno Setup 6\ISCC.exe
```

### Problem: PyInstaller error
**Solution:**
```bash
pip uninstall pyinstaller
pip install pyinstaller --upgrade
```

### Problem: Missing dependencies
**Solution:**
```bash
pip install -r requirements.txt --force-reinstall
```

### Problem: Executable doesn't run
**Solution:**
1. Check all files are present
2. Run from command prompt to see errors
3. Verify folder permissions

---

## 📁 Installation Contents | محتويات التثبيت

After installation, the folder contains | بعد التثبيت، يحتوي المجلد على:

```
C:\Program Files\etusat approvisionnement\
├── etusat_approvisionnement.exe    # Main application
├── LOGO ETUSAT 2022 01.ico         # Application icon
├── LOGO ETUSAT 2022 01.png         # Logo
├── LICENSE.txt                      # License
├── README.md                        # Documentation
├── CREDITS.txt                      # Credits
├── app_data.db                      # SQLite database
├── src\                             # Source code
│   ├── database\
│   ├── ui\
│   ├── utils\
│   └── services\
├── backups\                         # Automatic backups
└── archives\                        # Document archives
    ├── contracts\
    ├── invoices\
    ├── purchase_orders\
    ├── receipts\
    └── other\
```

---

## 🔐 Security & Permissions | الأمان والصلاحيات

### Admin Rights | صلاحيات المسؤول
- ✅ Required for installation only | مطلوبة للتثبيت فقط
- ✅ Not required to run application | غير مطلوبة لتشغيل التطبيق

### Data Storage | تخزين البيانات
- ✅ All data stored locally | جميع البيانات محلية
- ✅ No internet connection required | لا يحتاج اتصال بالإنترنت
- ✅ Automatic backups | نسخ احتياطية تلقائية
- ✅ SQLite database | قاعدة بيانات SQLite

---

## 📝 Important Files | الملفات المهمة

| File | Purpose |
|------|---------|
| `etusat_setup.spec` | PyInstaller configuration |
| `etusat_installer.iss` | Inno Setup script |
| `build_setup.bat` | Automated build script |
| `دليل_إنشاء_ملف_التثبيت.md` | Complete guide (Arabic) |
| `SETUP_QUICK_START.txt` | Quick reference |
| `كيفية_إنشاء_Setup.txt` | Simple guide (Arabic) |

---

## ✅ Pre-Distribution Checklist | قائمة التحقق قبل التوزيع

Before distributing the installer | قبل توزيع ملف التثبيت:

- [ ] Built executable successfully | تم بناء الملف التنفيذي بنجاح
- [ ] Created setup installer | تم إنشاء ملف التثبيت
- [ ] Tested installation on clean system | تم اختبار التثبيت على نظام نظيف
- [ ] Verified all features work | تم التحقق من عمل جميع الميزات
- [ ] Database initializes correctly | قاعدة البيانات تُنشأ بشكل صحيح
- [ ] Shortcuts work properly | الاختصارات تعمل بشكل صحيح
- [ ] Can uninstall cleanly | يمكن إلغاء التثبيت بنجاح

---

## ❓ FAQ | الأسئلة الشائعة

### Q: Does the target computer need Python?
**A:** No, the executable contains everything needed.

### س: هل يحتاج الجهاز المستهدف إلى Python؟
**ج:** لا، الملف التنفيذي يحتوي على كل شيء.

---

### Q: Why is the file size so large?
**A:** It includes Python runtime and all required libraries (PyQt6, matplotlib, etc.)

### س: لماذا حجم الملف كبير؟
**ج:** لأنه يحتوي على Python وجميع المكتبات المطلوبة.

---

### Q: Can I install on multiple computers?
**A:** Yes, you can distribute the installer to unlimited computers.

### س: هل يمكنني التثبيت على عدة أجهزة؟
**ج:** نعم، يمكنك توزيع ملف التثبيت على عدد غير محدود من الأجهزة.

---

### Q: Does it work offline?
**A:** Yes, no internet connection required after installation.

### س: هل يعمل بدون إنترنت؟
**ج:** نعم، لا يحتاج اتصال بالإنترنت بعد التثبيت.

---

## 🎉 Success! | نجح!

After following this guide, you will have | بعد اتباع هذا الدليل، سيكون لديك:

✅ Professional Windows installer | ملف تثبيت احترافي لويندوز
✅ Works on any Windows computer | يعمل على أي جهاز ويندوز
✅ Installs to C: drive automatically | يثبت في القرص C تلقائياً
✅ Creates shortcuts | ينشئ اختصارات
✅ Can be uninstalled | يمكن إلغاء تثبيته
✅ Ready for distribution | جاهز للتوزيع

---

## 📞 Support | الدعم

For more information, see | للمزيد من المعلومات، راجع:
- `دليل_إنشاء_ملف_التثبيت.md` - Complete detailed guide
- `SETUP_QUICK_START.txt` - Quick reference
- `كيفية_إنشاء_Setup.txt` - Simple guide
- `README.md` - Application documentation

---

## 📄 License | الترخيص

This project is licensed under the MIT License - see LICENSE.txt for details.

---

**Created:** 2025-11-05  
**Version:** 2.0  
**Developer:** ETUSAT  
**Platform:** Windows 7/8/10/11

---

Made with ❤️ for ETUSAT

