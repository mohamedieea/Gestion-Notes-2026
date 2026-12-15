import json
import os

QUIZ_DATA = {
    "systeme_ex": [
        {
            "id": 1,
            "question": "ما هو الدور الأساسي لنظام التشغيل (Système d'exploitation) في الحاسوب؟",
            "options": [
                "إدارة الموارد المادية والبرمجية وتشغيل البرامج",
                "تحرير النصوص وإنشاء الجداول الحسابية فقط",
                "حماية الشبكات من الفيروسات دون تشغيل الحاسوب",
                "تصميم الصور ثلاثية الأبعاد فقط"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 2,
            "question": "ماذا تعني خاصية « Multitâche » في نظام التشغيل؟",
            "options": [
                "تشغيل عدة برامج في الوقت نفسه",
                "السماح لعدة مستخدمين بالعمل عن بعد فقط",
                "تشغيل الحاسوب بدون قرص صلب",
                "حذف الملفات تلقائياً بعد إغلاق النافذة"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 3,
            "question": "أي من الأنظمة التالية يُعتبر نظام تشغيل متعدد المهام ومتعدد المستخدمين؟",
            "options": [
                "MS-DOS",
                "Windows / Linux / Unix",
                "BIOS",
                "Microsoft Word"
            ],
            "reponse": 1,
            "points": 1
        },
        {
            "id": 4,
            "question": "أين يقع زر « Démarrer » عادةً في شريط المهام (Barre des tâches) بويندوز؟",
            "options": [
                "في أعلى يمين الشاشة",
                "في يسار أسفل الشاشة",
                "في وسط سطح المكتب",
                "داخل سلة المهملات"
            ],
            "reponse": 1,
            "points": 1
        },
        {
            "id": 5,
            "question": "ما هو الاختصار بلوحة المفاتيح لفتح مستكشف ويندوز (Explorateur Windows)؟",
            "options": [
                "Windows + E",
                "Ctrl + P",
                "Alt + F4",
                "Ctrl + Z"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 6,
            "question": "في نافذة مستكشف ويندوز، ماذا يعرض الجزء الأيسر (Le volet de gauche)؟",
            "options": [
                "شجرة المجلدات والملفات (Arborescence)",
                "إعدادات الطابعة فقط",
                "سجل التصفح على الإنترنت",
                "قائمة الخطوط المثبتة"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 7,
            "question": "ما هو الفرق الجوهري بين « الملف (Fichier) » و« المجلد (Dossier) »؟",
            "options": [
                "الملف يجمع معلومات أو تعليمات، والمجلد ينظم الملفات ومجلدات أخرى",
                "المجلد لا يمكن تسميته والملف لا يمكن نقله",
                "الملف يوجد فقط على القرص C والمجلد فقط على USB",
                "لا يوجد أي فرق بينهما"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 8,
            "question": "ما هو الحد الأقصى لطول اسم الملف في نظام ويندوز حسب المقرر؟",
            "options": [
                "64 حرفاً",
                "128 حرفاً",
                "255 حرفاً",
                "1024 حرفاً"
            ],
            "reponse": 2,
            "points": 1
        },
        {
            "id": 9,
            "question": "بماذا تُقاس عادةً سعة أو حجم الملف (Sa taille)؟",
            "options": [
                "بالهيرتز (Hz)",
                "بالأوكتي / البايت (Octet)",
                "بالبكسل (Pixel)",
                "بالنقطة (Point)"
            ],
            "reponse": 1,
            "points": 1
        },
        {
            "id": 10,
            "question": "ما الامتداد الذي يميز ملفاً تنفيذياً / تطبيقاً قابلاً للتشغيل في ويندوز؟",
            "options": [
                ".txt",
                ".exe أو .com",
                ".jpg",
                ".pdf"
            ],
            "reponse": 1,
            "points": 1
        },
        {
            "id": 11,
            "question": "في المسار C:\\Doc_Info\\MesPhotos\\dessin1.jpg، ماذا يمثل C:\\؟",
            "options": [
                "الجذر (Racine) / القرص المحلي",
                "ملف صورة",
                "مجلداً فرعياً داخل MesPhotos",
                "اختصاراً على سطح المكتب"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 12,
            "question": "ما الامتداد المرتبط عادةً بملفات الصور في الدرس؟",
            "options": [
                ".jpg أو .png أو .bmp",
                ".xls أو .xlsx",
                ".doc أو .docx",
                ".wav"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 13,
            "question": "لتحديد عدة ملفات أو مجلدات متتالية (consécutifs)، أي مفتاح نبقيه مضغوطاً أثناء النقر؟",
            "options": [
                "Shift",
                "Alt",
                "Tab",
                "Esc"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 14,
            "question": "لتحديد عناصر غير متتالية (non consécutifs)، أي مفتاح نبقيه مضغوطاً؟",
            "options": [
                "Ctrl",
                "Shift",
                "Caps Lock",
                "Num Lock"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 15,
            "question": "بعد إنشاء مجلد جديد وكتابة اسمه، بأي مفتاح نؤكد التسمية؟",
            "options": [
                "Entrée (Enter)",
                "Echap (Esc)",
                "Delete",
                "F1"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 16,
            "question": "ماذا يحدث عند حذف ملف عادي في ويندوز قبل إفراغ سلة المهملات؟",
            "options": [
                "يُحذف نهائياً من القرص ولا يمكن استرجاعه",
                "ينتقل إلى سلة المهملات ويمكن استرجاعه عبر « Restaurer »",
                "يتحول تلقائياً إلى ملف مضغوط .rar",
                "يُرسل إلى البريد الإلكتروني"
            ],
            "reponse": 1,
            "points": 1
        },
        {
            "id": 17,
            "question": "ما وظيفة الأمر « Vider la corbeille »؟",
            "options": [
                "إعادة تسمية سلة المهملات",
                "حذف العناصر نهائياً وتحرير المساحة على القرص الصلب",
                "نسخ محتوى السلة إلى سطح المكتب",
                "إخفاء الأيقونات فقط"
            ],
            "reponse": 1,
            "points": 1
        },
        {
            "id": 18,
            "question": "ما الفرق بين « Copier » و« Couper (Déplacer) »؟",
            "options": [
                "Copier يضاعف العنصر مع بقاء الأصل، وCouper ينقله من مكانه الأصلي إلى وجهة جديدة",
                "Couper يضاعف العنصر وCopier يحذفه",
                "لا فرق بينهما في نظام ويندوز",
                "Copier يعمل فقط مع المجلدات"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 19,
            "question": "ما الاختصار بلوحة المفاتيح لنسخ عنصر (Copier)؟",
            "options": [
                "Ctrl + C",
                "Ctrl + V",
                "Ctrl + X",
                "Ctrl + Z"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 20,
            "question": "ما الاختصار بلوحة المفاتيح للتراجع عن آخر عملية (Annuler)؟",
            "options": [
                "Ctrl + Z",
                "Ctrl + C",
                "Ctrl + X",
                "Ctrl + A"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 21,
            "question": "ما الاختصار بلوحة المفاتيح لقص/نقل عنصر (Couper)؟",
            "options": [
                "Ctrl + X",
                "Ctrl + V",
                "Ctrl + C",
                "Ctrl + S"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 22,
            "question": "في النشاط التطبيقي 6، ما البرنامج المستعمل لضغط مجلد « Nom-prénom »؟",
            "options": [
                "WinRAR",
                "Paint",
                "WordPad",
                "Calculatrice"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 23,
            "question": "أين نجد معلومات مثل إصدار ويندوز، المعالج (Processeur)، والذاكرة RAM؟",
            "options": [
                "في خصائص النظام / الحاسوب (Propriétés)",
                "في شريط التمرير العمودي",
                "في قائمة الخطوط بـ Word",
                "في سلة المهملات فقط"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 24,
            "question": "كيف نفتح القائمة السياقية (Menu contextuel) على مساحة فارغة أو عنصر؟",
            "options": [
                "بالنقر بالزر الأيمن للفأرة (Clic-droit)",
                "بالضغط على مفتاح Shift مرتين",
                "بإغلاق النافذة",
                "بتحريك عجلة الفأرة فقط"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 25,
            "question": "ما فائدة إنشاء اختصار (Raccourci) لمجلد على سطح المكتب؟",
            "options": [
                "الوصول السريع إلى المجلد دون تكرار بياناته الأساسية",
                "زيادة سعة القرص الصلب",
                "تغيير لغة نظام التشغيل تلقائياً",
                "حذف المجلد الأصلي"
            ],
            "reponse": 0,
            "points": 1
        }
    ],
    "Word": [
        {
            "id": 1,
            "question": "ما هو برنامج معالجة النصوص (Logiciel de traitement de texte / Texteur)؟",
            "options": [
                "برنامج يسمح بإعداد وتنسيق وطباعة مستندات نصية",
                "برنامج لتشغيل بطاقات الشبكة فقط",
                "نظام تشغيل أساسي للحاسوب",
                "محرك بحث على الإنترنت"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 2,
            "question": "أي من البرامج التالية يُعد مثالاً على معالج نصوص؟",
            "options": [
                "Microsoft Word / OpenOffice Writer",
                "Microsoft Excel",
                "Windows Explorer",
                "VLC Media Player"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 3,
            "question": "ما المكونات الرئيسية لنافذة Microsoft Word 2010 المذكورة في الدرس؟",
            "options": [
                "الشريط (Le ruban)، منطقة التحرير (Zone de rédaction)، وشريط الحالة (Barre d'état)",
                "شريط الصيغ وأوراق العمل (Feuil1)",
                "شجرة الأقراص C وD وE",
                "سلة المهملات ولوحة التحكم"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 4,
            "question": "ماذا يعرض شريط الحالة (Barre d'état) أسفل نافذة Word؟",
            "options": [
                "رقم الصفحة، عدد الكلمات، اللغة، أوضاع العرض، والتكبير/التصغير (Zoom)",
                "أسماء المجلدات في القرص الصلب",
                "معادلات الجمع والمتوسط الحسابي",
                "قائمة الطابعات المثبتة على الشبكة فقط"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 5,
            "question": "عند إدخال النص في Word، كيف نبدأ فقرة جديدة؟",
            "options": [
                "بالضغط على مفتاح Entrée",
                "بالضغط على مفتاح Espace عشر مرات",
                "بإغلاق المستند وإعادة فتحه",
                "بالنقر على زر الطباعة"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 6,
            "question": "ما القاعدة الصحيحة للفصل بين الكلمات أثناء الرقن؟",
            "options": [
                "فصل الكلمات بمسافة واحدة فقط (un seul espace)",
                "ترك سطر فارغ بين كل كلمتين",
                "الضغط على Entrée بعد كل كلمة",
                "عدم ترك أي مسافة"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 7,
            "question": "كيف نحدد كلمة واحدة بسرعة في Word؟",
            "options": [
                "بالنقر المزدوج (Double-clic) على الكلمة",
                "بالضغط على Alt + F4",
                "بفتح قائمة Fichier",
                "بتغيير حجم الخط"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 8,
            "question": "كيف نحدد سطراً كاملاً عبر الهامش الأيسر؟",
            "options": [
                "بوضع المؤشر في الهامش الأيسر للسطر ثم النقر مرة واحدة",
                "بالنقر الثلاثي داخل منتصف الكلمة",
                "بالضغط على مفتاح Suppr",
                "بتصغير نافذة البرنامج"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 9,
            "question": "في تبويب Accueil، ضمن أي مجموعة نجد أزرار Couper وCopier وColler؟",
            "options": [
                "مجموعة Presse-papiers (الحافظة)",
                "مجموعة Illustrations",
                "مجموعة Arrière-plan de page",
                "مجموعة Pages"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 10,
            "question": "ماذا تعني الخطوط المتعرجة الحمراء والخضراء تحت الكلمات في Word؟",
            "options": [
                "الأحمر لأخطاء الإملاء والأخضر لأخطاء القواعد/النحو",
                "الأحمر للنصوص المنسوخة والأخضر للنصوص المطبوعة",
                "الأحمر للروابط والأخضر للجداول",
                "لا تحمل أي معنى"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 11,
            "question": "ما المستويات الهرمية الأربعة لتنظيم المستند المذكورة في الدرس؟",
            "options": [
                "Caractère، Paragraphe، Page، وSection",
                "Ligne، Colonne، Cellule، وFeuille",
                "Dossier، Fichier، Racine، وIcône",
                "Titre، Tableau، Image، وGraphique"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 12,
            "question": "أين نجد تنسيقات الخط (نوع الخط، الحجم، Gras، Italique، Souligné، اللون)؟",
            "options": [
                "في مجموعة Police ضمن تبويب Accueil (أو شريط الأدوات المصغر)",
                "في مجموعة Tableaux ضمن تبويب Insertion",
                "في سلة المهملات",
                "في إعدادات الشاشة"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 13,
            "question": "ما الفرق بين « Interligne » و« Espacement avant/après »؟",
            "options": [
                "Interligne هو التباعد بين أسطر الفقرة، وEspacement هو المسافة قبل أو بعد الفقرة",
                "كلاهما يعني لون خلفية الصفحة",
                "Interligne يخص الجداول فقط",
                "Espacement يخص حجم الخط فقط"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 14,
            "question": "ما أنواع المحاذاة (Alignements) للفقرات في Word؟",
            "options": [
                "À gauche، Centré، À droite، وJustifié",
                "Haut، Bas، Diagonal، وCirculaire",
                "Portrait وPaysage فقط",
                "1.0 و1.5 وDouble فقط"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 15,
            "question": "ما وظيفة أداة نسخ التنسيق (Reproduire la mise en forme / الفرشاة)؟",
            "options": [
                "نقل تنسيق الأحرف والفقرات من نص إلى نص آخر",
                "حذف المستند نهائياً",
                "إدراج جدول جديد",
                "تغيير اسم الملف"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 16,
            "question": "ما هي « الخلية (Cellule) » في جدول Word؟",
            "options": [
                "المنطقة المستطيلة الناتجة عن تقاطع سطر وعمود",
                "هامش الصفحة العلوي",
                "رأس الصفحة فقط",
                "إطار الصورة"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 17,
            "question": "من أي تبويب ندرج جدولاً أو صورة أو أشكالاً أو WordArt أو SmartArt؟",
            "options": [
                "تبويب Insertion",
                "تبويب Révision",
                "تبويب Affichage",
                "تبويب Fichier فقط"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 18,
            "question": "أي صيغ الصور التالية مدعومة في Word 2010 حسب الدرس؟",
            "options": [
                "JPG (JPEG)، PNG، BMP، وWMF",
                "MP3 وMP4 فقط",
                "XLSX وCSV فقط",
                "EXE وBAT فقط"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 19,
            "question": "عند تحديد صورة في Word، أي مجموعات تظهر تحت « Outils Image > Format »؟",
            "options": [
                "Ajuster، Style d'image، Organiser، وTaille",
                "Formules، Fonctions، وGraphiques",
                "Puces، Numérotation، وInterligne",
                "Marges، Orientation، وColonnes"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 20,
            "question": "ما خيارات اتجاه الورقة (Orientation) في إعداد الصفحة؟",
            "options": [
                "Portrait (عمودي) وPaysage (أفقي)",
                "Gauche وDroite فقط",
                "Normal وGras فقط",
                "Zoom 100% و200% فقط"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 21,
            "question": "أين يظهر رأس الصفحة (En-tête) وتذييلها (Pied de page)؟",
            "options": [
                "في الشريط العلوي والسفلي للصفحات",
                "داخل الخلايا الحسابية فقط",
                "في شريط المهام لنظام ويندوز",
                "خارج حدود الورقة عند الطباعة"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 22,
            "question": "متى نحتاج إلى استخدام المقاطع (Sections) في مستند Word؟",
            "options": [
                "عند الرغبة في ترقيم جزئي أو أعمدة متعددة أو رؤوس وتذييلات مختلفة في أجزاء من المستند",
                "فقط عند تغيير لون الخط",
                "فقط عند حفظ الملف بصيغة .txt",
                "عند إغلاق البرنامج"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 23,
            "question": "من أين نضيف حدود الصفحة (Bordures de page) في Word؟",
            "options": [
                "من مجموعة Arrière-plan de page في تبويب Mise en page",
                "من مجموعة Presse-papiers في تبويب Accueil",
                "من شريط الحالة السفلي",
                "من نافذة البحث في ويندوز"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 24,
            "question": "في النشاط التطبيقي 8، ما هي الهوامش المحددة للمستند؟",
            "options": [
                "يسار 2,5 سم، يمين 2,5 سم، أعلى 2 سم، أسفل 2 سم",
                "يسار 1 سم، يمين 1 سم، أعلى 1 سم، أسفل 1 سم",
                "يسار 5 سم، يمين 5 سم، أعلى 4 سم، أسفل 4 سم",
                "بدون هوامش (0 سم)"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 25,
            "question": "كيف نصل إلى خيارات الطباعة (Imprimer) في Word؟",
            "options": [
                "بالنقر على قائمة Fichier ثم اختيار Imprimer",
                "بالنقر المزدوج على سلة المهملات",
                "بفتح مستكشف ويندوز",
                "بالضغط على مفتاح Suppr"
            ],
            "reponse": 0,
            "points": 1
        }
    ],
    "Excel": [
        {
            "id": 1,
            "question": "ما هو المجدول (Tableur / Chiffrier)؟",
            "options": [
                "برنامج لإنشاء واستغلال الجداول الإلكترونية وإجراء الحسابات والرسوم البيانية",
                "برنامج لتشغيل مقاطع الفيديو فقط",
                "نظام تشغيل لإدارة الذاكرة",
                "متصفح لعرض مواقع الويب"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 2,
            "question": "أي من البرامج التالية يُعد من برامج المجدولات (Tableurs)؟",
            "options": [
                "Microsoft Excel / LibreOffice Calc / Lotus 123",
                "Microsoft Word / WordPad",
                "Paint / Photoshop",
                "Windows Defender"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 3,
            "question": "ما الفرق بين المصنف (Classeur) وورقة الحساب (Feuille de calcul)؟",
            "options": [
                "المصنف هو ملف إلكتروني قد يضم عدة أوراق حساب",
                "ورقة الحساب تحتوي على عدة مصنفات",
                "المصنف هو سطر واحد فقط",
                "لا علاقة بين المصنف وأوراق الحساب"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 4,
            "question": "كم يبلغ عدد الأسطر والأعمدة في ورقة حساب Excel حسب المقرر؟",
            "options": [
                "1 048 576 سطراً و16 384 عموداً",
                "100 سطر و26 عموداً",
                "65 536 سطراً و100 عمود",
                "10 000 سطر و1 000 عمود"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 5,
            "question": "ما مرجع / عنوان الخلية الواقعة عند تقاطع العمود A والسطر 2؟",
            "options": [
                "A2",
                "2A",
                "AA2",
                "B2"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 6,
            "question": "أي من الأمثلة التالية يُعد صيغة (Formule) في Excel؟",
            "options": [
                "=D3+D4 أو =420*15",
                "Lycée Ibn Batouta",
                "01/06/2011",
                "40%"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 7,
            "question": "بأي رمز تبدأ دائماً أي صيغة أو دالة في Excel؟",
            "options": [
                "علامة التساوي (=)",
                "علامة النجمة (*)",
                "علامة النقطتين (:)",
                "علامة الاستفهام (?)"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 8,
            "question": "كيف نحدد نطاقاً متصلاً من الخلايا من B1 إلى D5؟",
            "options": [
                "ننقر على B1 ثم نسحب إلى D5، ونكتبه B1:D5",
                "نكتب B1;D5 ونغلق البرنامج",
                "ننقر على رقم العمود B فقط",
                "نضغط على Ctrl + P"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 9,
            "question": "كيف نحدد نطاقين متباعدين من الخلايا؟",
            "options": [
                "نحدد النطاق الأول، نضغط باستمرار على Ctrl، ثم نحدد النطاق الثاني",
                "نضغط على مفتاح Suppr",
                "نعيد تسمية الورقة",
                "نفتح نافذة الطباعة"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 10,
            "question": "ما اسم أداة السحب الموجودة في أسفل يمين الخلية المحددة (المربع الأسود الصغير)؟",
            "options": [
                "مقبض التعبئة / النسخ المتزايد أو المتكرر (Recopie incrémentée)",
                "شريط الصيغ",
                "رأس العمود",
                "تخطيط الصفحة"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 11,
            "question": "كيف نغير اسم ورقة حساب في Excel؟",
            "options": [
                "ننقر بزر الفأرة الأيمن على تبويب الورقة ونختار Renommer",
                "نحذف الورقة وننشئ أخرى",
                "نكتب الاسم داخل الخلية A1 فقط",
                "نغير لون الخط"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 12,
            "question": "ماذا تفعل أداة « Fusionner et centrer »؟",
            "options": [
                "تدمج الخلايا المحددة وتوسّط النص بداخلها",
                "تحذف جميع الأرقام من العمود",
                "تُدرج رسماً بيانياً",
                "تحمي المصنف بكلمة سر"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 13,
            "question": "ما الصيغة الصحيحة لحساب جداء محتوى الخلية B4 في الخلية C4؟",
            "options": [
                "=B4*C4",
                "B4*C4=",
                "=B4xC4",
                "PRODUIT(B4:C4)"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 14,
            "question": "ماذا تعني النقطتان (:) داخل الدالة =SOMME(B2:B5)؟",
            "options": [
                "نطاق يمتد من الخلية B2 إلى الخلية B5",
                "قسمة B2 على B5",
                "مقارنة منطقية",
                "إضافة نص"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 15,
            "question": "ما نتيجة =MAX(6; -6; -10)؟",
            "options": [
                "6",
                "-6",
                "-10",
                "0"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 16,
            "question": "ما نتيجة =MIN(56; 2000; 3; 320)؟",
            "options": [
                "3",
                "56",
                "320",
                "2000"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 17,
            "question": "ما نتيجة =PUISSANCE(9; 2)؟",
            "options": [
                "81",
                "18",
                "11",
                "7"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 18,
            "question": "ما نتيجة =PRODUIT(3; 4; 5; 2)؟",
            "options": [
                "120",
                "14",
                "60",
                "24"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 19,
            "question": "ماذا تُرجع الدالة =MAJUSCULE(\"maroc\")؟",
            "options": [
                "MAROC",
                "maroc",
                "Maroc",
                "5"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 20,
            "question": "أي دالة تُستعمل لحساب المعدل الحسابي لمجموعة قيم؟",
            "options": [
                "MOYENNE",
                "MAX",
                "MIN",
                "PI"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 21,
            "question": "ما هو المرجع النسبي (Référence relative)؟",
            "options": [
                "مرجع يتغير تلقائياً حسب موقع الخلية عند نسخ الصيغة (مثل A1)",
                "مرجع ثابت لا يتغير أبداً عند النسخ",
                "اسم ملف خارجي",
                "عنوان موقع إلكتروني"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 22,
            "question": "كيف نثبت مرجع الخلية C3 كمرجع مطلق (Référence absolue) عند نسخ الصيغة؟",
            "options": [
                "بكتابتها $C$3",
                "بكتابتها C3$",
                "بكتابتها (C3)",
                "بكتابتها /C/3"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 23,
            "question": "ما العلاقة بين الرسم البياني (Graphique) والبيانات في جدول Excel؟",
            "options": [
                "مرتبطان ديناميكياً؛ أي تغيير في بيانات الجدول يحدّث الرسم البياني تلقائياً",
                "الرسم البياني صورة ثابتة لا تتغير أبداً",
                "الرسم البياني يحذف بيانات الجدول",
                "لا يمكن إنشاء رسم بياني إلا بعد إغلاق المصنف"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 24,
            "question": "من أي تبويب ننشئ مخططاً بيانياً (Graphique) في Excel؟",
            "options": [
                "تبويب Insertion (مجموعة Graphiques)",
                "تبويب Fichier فقط",
                "تبويب Données فقط",
                "تبويب Affichage فقط"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 25,
            "question": "في الورشة 8 / التطبيقات البيانية، أي نوع مخطط يعتمد على القطاعات الدائرية؟",
            "options": [
                "Secteurs (دائري)",
                "Histogramme (مدرج/أعمدة)",
                "Courbe (منحنى)",
                "Nuage de points"
            ],
            "reponse": 0,
            "points": 1
        }
    ]
}


def generer_quiz_module2(base_path="www/Module 2"):
    for folder_name, questions in QUIZ_DATA.items():
        data_dir = os.path.join(base_path, folder_name, "data")
        os.makedirs(data_dir, exist_ok=True)

        payload = {
            "module": "Module 2",
            "theme": folder_name,
            "total_questions": len(questions),
            "questions": questions
        }

        output_file = os.path.join(data_dir, "quiz.json")
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)

        print(f"تم إنشاء: {output_file} ({len(questions)} سؤال)")


if __name__ == "__main__":
    generer_quiz_module2()