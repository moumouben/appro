# 🚀 تشغيل التطبيق | Running the Application

## الطريقة الأولى: النقر المزدوج (الأسهل) | Method 1: Double-Click (Easiest)

1. افتح مجلد التطبيق
   ```
   c:\Users\INFORMATICIEN_ETUS\Desktop\appro
   ```

2. انقر نقراً مزدوجاً على `run.bat`

3. سيتم تشغيل التطبيق تلقائياً ✅

---

## الطريقة الثانية: سطر الأوامر | Method 2: Command Line

### Windows
```cmd
cd c:\Users\INFORMATICIEN_ETUS\Desktop\appro
python main.py
```

### Linux/Mac
```bash
cd ~/Desktop/appro
python main.py
```

---

## الطريقة الثالثة: مع التحميل التدريجي | Method 3: With Splash Screen

```cmd
cd c:\Users\INFORMATICIEN_ETUS\Desktop\appro
python launch_gui.py
```

---

## تحقق من التثبيت | Verify Installation

قبل التشغيل، تأكد من تثبيت المتطلبات:

```cmd
python verify_setup.py
```

أو اختبر المكونات:

```cmd
python test_app.py
```

---

## 🛠️ استكشاف الأخطاء | Troubleshooting

### المشكلة: Python غير معروف
**الحل:**
```
1. اضغط Win + R
2. اكتب: cmd
3. اكتب: python --version
4. إذا لم يعمل، أعد تثبيت Python من https://python.org
```

### المشكلة: PyQt6 غير مثبت
**الحل:**
```cmd
pip install PyQt6
```

### المشكلة: قاعدة البيانات فارغة
**الحل:**
```cmd
python init_sample_data.py
```

---

## 📝 محتويات البيانات النموذجية | Sample Data

بعد تشغيل `init_sample_data.py`، ستحصل على:

✅ **4 موردون | 4 Suppliers:**
- Fournisseur A (Alger)
- Fournisseur B (Oran)
- Fournisseur C (Constantine)
- Fournisseur D (Blida)

✅ **8 مواد | 8 Articles:**
- Vis M4 - 0.50 DZD
- Roulement 6205 - 25.00 DZD
- Chaîne 10x20 - 5.00 DZD
- Huile moteur 5L - 8.50 DZD
- Filtre à air - 12.00 DZD
- Courroie trapézoïdale - 15.00 DZD
- Tige filetée M10 - 2.50 DZD
- Écrou hexagonal - 0.30 DZD

---

## 🎮 أول الخطوات | First Steps

### 1. تغيير اللغة | Change Language
استخدم القائمة المنسدلة في الشريط الجانبي
- 🇸🇦 العربية (Arabic)
- 🇫🇷 Français (French)
- 🇬🇧 English

### 2. استكشاف لوحة التحكم | Explore Dashboard
انقر على "Dashboard" لرؤية:
- تنبيهات المخزون المنخفض
- الطلبات المعلقة

### 3. إضافة مورد جديد | Add New Supplier
- اضغط على "Suppliers"
- انقر "Add"
- أدخل البيانات
- انقر "Save"

### 4. إضافة مادة جديدة | Add Article
- اضغط على "Articles"
- انقر "Add"
- أدخل الكود والاسم والسعر
- اختر المورد
- انقر "Save"

### 5. إنشاء طلب شراء | Create Purchase Order
- اضغط على "Purchase Orders"
- انقر "Add"
- اختر المورد
- أضف المواد والكميات
- انقر "Save"

### 6. استلام البضائع | Receive Goods
- اضغط على "Receipts"
- انقر "Add"
- حدد الطلب والمادة
- أدخل الكمية المستلمة
- انقر "Save" → يتم تحديث المخزون تلقائياً ✅

### 7. عرض التقارير | View Reports
- اضغط على "Reports"
- اختر علامة التبويب (Inventory/Movements/Suppliers)
- انقر "Export" لتحميل ملف Excel

---

## 💾 ملفات التطبيق الرئيسية | Main Application Files

```
appro/
├── main.py              ← نقطة البداية | Entry point
├── run.bat              ← بدء سريع | Quick start
├── launch_gui.py        ← بدء مع الشاشة الأولى | With splash screen
├── app_data.db         ← قاعدة البيانات | Database
├── init_sample_data.py  ← بيانات نموذجية | Sample data
├── test_app.py         ← اختبار المكونات | Test components
├── verify_setup.py     ← التحقق من الإعدادات | Verify setup
├── requirements.txt    ← المتطلبات | Dependencies
├── README.md          ← الوثائق الكاملة | Full docs
├── QUICKSTART.md      ← دليل سريع | Quick guide
└── src/               ← كود المصدر | Source code
    ├── database/      ← قاعدة البيانات | Database
    ├── ui/           ← واجهات المستخدم | UI modules
    └── utils/        ← أدوات مساعدة | Utilities
```

---

## ✅ تم! | All Set!

التطبيق جاهز للعمل الآن! 🎉

**ما التالي؟**
1. افتح `run.bat` أو اكتب `python main.py`
2. اختر اللغة
3. ابدأ في إدارة المخزون!

Happy Supply Management! 📦✨
