# Nuclear Isotope Audit

مشروع مستقل لتحليل بيانات النظائر النووية ومقارنة فرضية «الصندوق الثنائي والفاقد الطوبي» مع بيانات AME2020 المنشورة. لا يغيّر المشروع ملفات Prism أو أي محرك آخر في المستودع.

## ما يفعله البرنامج

- تنزيل ملفات NUBASE2020 وAME2020 الأصلية من IAEA-NDS / Atomic Mass Data Center.
- حفظ النسخ الخام في `data/raw/` وإعادة استخدامها عند التشغيل اللاحق.
- تحليل سجلات NUBASE مع الاحتفاظ بمؤشر الحالة ورمزها، وفصل مرشحي الحالة الأرضية عن المتزامرات والحالات التي لا يمكن حسم نوعها آلياً.
- تحليل AME2020 باستخدام مواضع الأعمدة الثابتة المعلنة في رأس الملف.
- مطابقة AME2020 مع سجلات NUBASE الأرضية المرشحة فقط؛ لا تُسند كتلة الحالة الأرضية إلى المتزامرات أو المستويات.
- حساب:
  - `U = 2Z + N`
  - `D = Z + 2N`
  - `C_raw = 0.012 A`
  - `C_cancel = 0.008 min(U,D)`
  - `Residual_signed = 0.004 (N-Z)`
  - `Residual_absolute = 0.004 |N-Z|`
- مقارنة المتبقي المطلق بمكافئ نقص الكتلة المشتق من طاقة الربط في AME2020.
- إنتاج CSV، رسوم PNG، تقرير عربي، وتشخيصات للقارئ.

## التشغيل على الهاتف أو الحاسوب

من داخل هذا المجلد:

```bash
python -m pip install -r requirements.txt
python main.py
```

يلزم اتصال إنترنت عند أول تشغيل لتنزيل ملفات المصدر. لا يحتاج التشغيل اللاحق إلى تنزيل جديد ما دامت الملفات الخام موجودة وصالحة.

## التشغيل من GitHub Actions

افتح تبويب Actions ثم اختر **Nuclear Isotope Audit and Cumulative Validation** واضغط **Run workflow**. التشغيل يدوي فقط؛ لا يوجد تشغيل تلقائي عند كل commit. بعد انتهاء المهمة تُرفع نسخة artifact باسم `nuclear-isotope-audit-outputs`، وتُؤرشف ملفات `outputs/` و`data/raw/` في المستودع تلقائياً إذا نجح التشغيل.

## الملفات الناتجة

تُكتب في `outputs/`:
- `isotope_model_comparison.csv`
- `nubase2020_parsed.csv`
- `ame2020_parsed.csv`
- `ground_state_candidates.csv`
- `non_ground_states_isomers_levels.csv`
- `element_coverage_118.csv`
- `illustrative_nuclei_Fe56_Ni62_Pb208_U238.csv`
- `parser_diagnostics.txt`
- `report_ar.md`
- رسوم PNG، و`fatal_error.txt` عند فشل التشغيل.

## قواعد البيانات والتفسير

- NUBASE2020 وAME2020 مجموعتا بيانات مستقلتان منشورتان؛ راجع أوراقهما العلمية.
- قيمة `0.004(N-Z)` تعريف جبري داخل النموذج وليست نتيجة قياس مستقلة.
- الفرق `C_raw-C_cancel` يساوي `0.004|N-Z|` وليس المتبقي الموقّع في الحالات التي يكون فيها `N<Z`.
- نقص الكتلة المعروض مشتق من طاقة الربط المنشورة: `(BE/A × A) / 931.49410242` بوحدة u.
- هذا المشتق ليس قياساً مستقلاً إضافياً ولا ينبغي الخلط بينه وبين Mass Excess.
- علامة `#` تعني قيمة مقدرة/مستنتجة في ملفات المصدر، و`*` تعني كمية غير قابلة للحساب؛ يحتفظ البرنامج بهذه العلامات ولا يحولها إلى أرقام.
- تصنيف الحالة الأرضية يعتمد على مؤشر NUBASE `i=0` بوصفه مرشحاً؛ لا يُعد حكماً مستقلاً على ترتيب الحالات. المؤشرات 3–6 واللاحقات p/q/r/x قد تمثل مستويات أو متزامرات إضافية، لذلك تحفظ كفئات ملتبسة.
- لا يثبت البرنامج قانوناً فيزيائياً جديداً أو تفسيراً لكتلة النيوكليون أو QCD.

## مسار مستقل: العيب الكتلي التراكمي وقيمة 0.016u

هذا المسار لا يعامل 0.016u كطوبة أو حد صندوق. يختبر تغير مكافئ عيب الكتلة بين نظيرين للعنصر نفسه يفصل بينهما نيوترونان:

`ΔD₂ = D(Z,N+2)-D(Z,N) = S₂n/c²`

- البرنامج: [mass_defect_016_cumulative_test.py](./mass_defect_016_cumulative_test.py).
- سجل الفرضية والنتائج: [MASS_DEFECT_016_CUMULATIVE_REFRAME_2026-12-04.md](./notes/MASS_DEFECT_016_CUMULATIVE_REFRAME_2026-12-04.md).
- التقرير الناتج: [report_ar_mass_defect_016_cumulative.md](./outputs/report_ar_mass_defect_016_cumulative.md).
- نتائج النوافذ: [mass_defect_two_neutron_cumulative_windows.csv](./outputs/mass_defect_two_neutron_cumulative_windows.csv).
- ملخص العناصر: [mass_defect_two_neutron_element_summary.csv](./outputs/mass_defect_two_neutron_element_summary.csv).
- مقارنة nn/pp/pn: [mass_defect_nucleon_pair_comparisons.csv](./outputs/mass_defect_nucleon_pair_comparisons.csv).
- المقارنة المضبوطة على نوى البداية المشتركة: [mass_defect_matched_pair_comparisons.csv](./outputs/mass_defect_matched_pair_comparisons.csv).
- فروق المقارنات المزدوجة وفواصل bootstrap: [mass_defect_matched_pair_differences.csv](./outputs/mass_defect_matched_pair_differences.csv).
- التشغيل الناجح: [GitHub Actions #26](https://github.com/19REKo91/assistant-cloud-memory/actions/runs/47335808791).
- اختُبر S₂n من طاقة الربط، ثم قورن مستقلاً بحساب الكتل الذرية AME2020.
- النتيجة وصفية؛ قرب 0.016 من الوسيط لا يثبت كمّاً ثابتاً أو منشأ القوة النووية.
- في سير العمل، يُستخدم `validate.py --skip-legacy-box` كي لا يعاد تفسير 0.016 على أنها طوبة في هذا المسار.

### فصل كولوم عن عدم التماثل

- البرنامج: [mass_defect_016_coulomb_symmetry_test.py](./mass_defect_016_coulomb_symmetry_test.py).
- يفصل مساهمات كولوم وعدم التماثل والاقتران في صيغة الكتلة شبه التجريبية، باستخدام النوى الابتدائية المشتركة نفسها.
- يختبر المعاملات القياسية ثم ملاءمةً على مجموعة تدريب واختبار محجوز حسب النواة الابتدائية، مع إبقاء مقارنتي كل نواة في القسم نفسه.
- هذا اختبار تحكمي شبه تجريبي، وليس نموذجاً مجهرياً أو إثباتاً لمنشأ القوى النووية.

## المصادر

- NUBASE2020: F.G. Kondev et al., *Chinese Physics C* 45 (2021) 030001.
- AME2020: W.J. Huang et al. and M. Wang et al., *Chinese Physics C* 45 (2021) 030002 and 030003.
- NUBASE2020: https://www-nds.iaea.org/amdc/ame2020/nubase_4.mas20.txt
- AME2020: https://www-nds.iaea.org/amdc/ame2020/mass_1.mas20.txt

## حالة التحقق

التشغيل اليدوي ينفذ التدقيق الأساسي، ثم تحليل التراكم داخل السلاسل النظائرية، ثم تحققاً مستقلاً من حسابات التراكم. لا تعتبر النتائج ناجحة حتى تنتهي الخطوات الثلاث وتُفحص ملفات التقرير والتشخيص.
