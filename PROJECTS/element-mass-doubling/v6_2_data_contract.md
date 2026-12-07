# عقد البيانات والتحقق لإصدار Binary Box Model v6.2

**الحالة:** مصادر AME2020 وNUBASE2020 مطابقة؛ ملف v6.2 منفصل أُنشئ من البيانات المدققة. لا يمس v6.1.1 أو نتائجه.

## 1. مصدر كل حقل

| الحقل | المصدر | طريقة النقل |
|---|---|---|
| Z, Symbol, A, Isotope | قائمة الاختيار الحالية | لا تغيير في الاختيار |
| M | AME2020 atomic mass | micro-u ÷ 1,000,000 |
| Mass_Uncertainty | AME2020 atomic-mass uncertainty | micro-u ÷ 1,000,000، مع `Mass_Uncertainty_Unit=u` |
| Mass_Uncertainty_keV | مشتق من Mass_Uncertainty | × 931494.102 |
| Mass_Type | علامة # في حقل atomic mass في AME2020 | # = Estimated، وغيابها = Experimental |
| Mass_Precision_Class | Mass_Uncertainty_keV | High ≤1؛ Medium >1 و≤100؛ Low >100؛ Unknown عند غياب القيمة |
| Stability_Status | NUBASE2020 T | stbl = Stable، والقيمة العددية = Radioactive |
| Half_Life_Raw, Half_Life_Unit | NUBASE2020 T والوحدة | حفظ النص والوحدة الخام |
| Half_Life_Uncertainty | NUBASE2020 dT | رقم فقط إذا كان dT رقمياً، وبوحدة T نفسها |
| Half_Life_Qualifier | NUBASE2020 dT | حفظ النص الخام إذا كان حدّاً مثل > أو <؛ لا يُحوّل إلى عدم يقين |
| Half_Life_Estimated_Marker | علامة # في حقل T في NUBASE | حقل مستقل عن Mass_Type |
| Spin_Parity_Raw, Decay_Modes_Raw | NUBASE2020 | حفظ الخام |
| AME_Source_Line, NUBASE_Source_Line | ملفات المصدر الخام | مرجع تتبع لكل سجل |

## 2. تصنيفات المصدر المتحققة

- AME2020: 102 Experimental و16 Estimated.
- فئات دقة الكتلة: 59 High و43 Medium و16 Low و0 Unknown.
- NUBASE dT: 41 قيمة رقمية، 10 Qualifiers، و67 قيمة مفقودة.
- اختيار A في Z=93–118 يطابق جدول الإغلاق النهائي 26/26.
- جميع سجلات (Z,A) المختارة موجودة في AME2020 وNUBASE2020.

## 3. قواعد لا يجوز كسرها

1. لا يُستخدم عدم يقين الكتلة في حساب P؛ موضع الصندوق يعتمد على M وحدها.
2. لا يُستخدم dT qualifier بوصفه عدم يقين عددي.
3. لا تُحوّل القيم المفقودة إلى صفر؛ تبقى NaN.
4. لا تخلط علامة # في AME للكتلة مع علامة # في NUBASE لنصف العمر.
5. عدم يقين AME2020 هو 1σ؛ لا يُفترض أن dT في NUBASE2020 مستوى ثقة موحد.
6. قيمة b تبقى 0.01691u.
7. معادلات n,L,U,P,P_comp,P_Z,P_pi,C_Z لا تتغير في هذا التحديث.
8. v6.1.1 ونتائج تشغيله تبقى كما هي.

## 4. فحوص v6.2

- 118 سجلاً، Z متسلسل وفريد، رمز ونظير متطابقان مع A.
- كتل AME موجبة ومحددة.
- عدم يقين الكتلة غير سالب أو NaN عند الغياب.
- تطابق Mass_Uncertainty_keV مع Mass_Uncertainty × 931494.102.
- تطابق Mass_Type مع علامة AME #.
- تطابق Mass_Precision_Class مع حدود keV.
- فصل dT الرقمي عن Qualifier وعن Missing.
- مطابقة حالة الاستقرار مع T الخام.
- حفظ علامات # في NUBASE بشكل مستقل.
- تطابق اختيار النظائر Z=93–118 مع جدول الإغلاق النهائي.
- بقاء معادلات الصندوق كما في v6.1.1.

## 5. ملاحظة التنفيذ

ملف `binary_box_model_v6_2.py` يحتوي البيانات الموثقة داخله لتسهيل التشغيل المنفرد على PyramIDE. لم يُشغّل الملف بعد في هذه المرحلة؛ الاختبارات الموجودة داخله يجب أن تنجح قبل اعتماد نتائج v6.2.
