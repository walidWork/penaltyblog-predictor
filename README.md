# ⚽ Penalty Blog Predictor — واجهة تفاعلية للتنبؤ بالمباريات

واجهة ويب تفاعلية مبنية على مكتبة [penaltyblog](https://github.com/martineastwood/penaltyblog) (الإصدار 1.14.0) لتدريب نماذج إحصائية على نتائج المباريات وتوقع أسواق متعددة.

## المميزات

- **جلب بيانات حديثة** من [Football-Data.co.uk](https://www.football-data.co.uk/) مباشرة:
  - الدوريات: Premier League، La Liga، Bundesliga، Serie A، Ligue 1
  - المواسم: 2024-2025، 2023-2024، 2022-2023
- **رفع CSV** خاص بك (أعمدة: `home,away,goals_home,goals_away`) أو استخدام بيانات تجريبية.
- **نماذج متعددة:** Dixon-Coles، Poisson، Bivariate Poisson.
- **توقعات متعددة الأسواق** لكل مباراة:
  - 1X2 (فوز المضيف / تعادل / فوز الضيف)
  - BTTS (نعم / لا)
  - Double Chance (1X / X2)
  - Over 1.5 / 2.5 / 3.5
  - Draw No Bet
  - Asian Handicap للمضيف والضيف (-1.5 إلى +1.5)
  - جدول احتمالات النتيجة الدقيقة (0–6 أهداف لكل فريق)
  - متوقعات الأهداف لكل فريق والإجمالي
  - Expected Points، توزيعات الأهداف، ومعاملات النموذج

## التشغيل

```powershell
cd penaltyblog
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .   # أو: pip install penaltyblog streamlit pandas numpy
.\.venv\Scripts\python.exe -m pip install streamlit
.\.venv\Scripts\python.exe -m streamlit run app.py
```

ثم افتح: http://127.0.0.1:8501

> **ملاحظة Windows:** إذا لم تتوفر Microsoft Visual C++ Build Tools، فشل بناء إضافات Cython عند `pip install -e .`. الحل البديل: `pip install penaltyblog` (نسخة جاهزة) أو نسخ ملفات `.pyd` من الحزمة المثبتة إلى مجلد `penaltyblog/`.

## الاستخدام

1. من الشريط الجانبي فعّل **«جلب بيانات حديثة (Football-Data.co.uk)»**.
2. اختر الدوري والموسم (مثلاً ENG Premier League — 2024-2025).
3. اختر النموذج واضغط **«تدريب النموذج»**.
4. اختر الفريق المضيف والضيف لعرض جميع التوقعات.

## ملفات المشروع

| الملف | الوصف |
|-------|-------|
| `app.py` | واجهة Streamlit التفاعلية |
| `demo.py` | سكربت تجريبي سريع لتدريب Dixon-Coles وطباعة التوقعات |
| `penaltyblog/` | كود مكتبة penaltyblog (المصدر الأصلي) |

## الاختبارات

```powershell
.\.venv\Scripts\python.exe -m pytest -q -m "not local"
```

## إخلاء مسؤولية

التوقعات لأغراض تحليلية وتعليمية فقط، وليست نصيحة للمراهنة. البيانات من Football-Data.co.uk وملك لأصحابها.

## الترخيص

MIT — راجع [LICENCE](LICENCE). المكتبة الأصلية من تطوير [Martin Eastwood](https://github.com/martineastwood/penaltyblog).
