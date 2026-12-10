# فهرس المشاريع — assistant-cloud-memory

هذا الملف هو نقطة الدخول إلى المشاريع الموجودة تحت `PROJECTS/`. لا يعني وجود ملف أو إصدار هنا أنه معتمد علمياً أو نشط تنفيذياً؛ راجع وثيقة التسليم الخاصة بكل مسار.

## 0. مثلث العناصر — التأسيس العلمي الجديد

المسار: [`PROJECTS/elements-triangle/`](./elements-triangle/)

- [README.md](./elements-triangle/README.md) — دليل المشروع وسجلات البحث.
- [ELEMENTS_TRIANGLE_FOUNDATION_0.1.md](./elements-triangle/ELEMENTS_TRIANGLE_FOUNDATION_0.1.md) — ميثاق التأسيس العلمي الجديد، مستقل عن الإصدارات التاريخية لإطار المثلث الكوني.
- [ET-R01 — Hydrogen atomic baseline](./elements-triangle/research/ET-R01_HYDROGEN_ATOMIC_BASELINE_2026-11-29.md) — الاختبار الذري الأول ومراجعة تطبيق مبرهنة الفيريال.
- [ET-R02 — Multi-electron virial test](./elements-triangle/research/ET-R02_MULTIELECTRON_VIRIAL_TEST_2026-11-29.md) — اختبار الفيريال للهيليوم والليثيوم وتحديد دورها كقيد اتساق.
- [ET-R03 — Electron-cloud spatial scale](./elements-triangle/research/ET-R03_ELECTRON_CLOUD_SPATIAL_SCALE_2026-11-29.md) — تعريف مرشح لمقياس مكاني ذري قابل للتعميم.

**الحالة:** تأسيس وبحث مفتوح؛ لا يحتوي معادلات أضلاع أو زوايا معتمدة، ولا يغيّر أي مرجع تاريخي.

## 0.5. تدقيق النظائر النووية

المسار: [`PROJECTS/nuclear-isotope-audit/`](./nuclear-isotope-audit/)

- [اختبار العشوائية المشروطة لبواقي النظائر المتساوية A](./nuclear-isotope-audit/reports/2026-12-05_isobar-brick-conditional-randomization-results.md) — 9,999 محاكاة؛ لا دلالة لاصطفاف 0.008u أو 0.016u بعد تصحيح اختيار الشبكة.
- [تدقيق AME2020 وNUBASE2020 استعداداً لـv6.2](./nuclear-isotope-audit/reports/2026-12-07_v6_2_AME2020_selected_mass_source_audit.md) و[تدقيق نصف العمر](./nuclear-isotope-audit/reports/2026-12-07_v6_2_NUBASE2020_selected_half_life_source_audit.md) — مطابقة مستقلة لمصادر الكتلة والاستقرار للنظائر الـ118، مع جدولي CSV.
- [تدقيق CIAAW 2024 Z=41–60](./nuclear-isotope-audit/reports/2026-12-07_CIAAW_2024_Z41-60_audit.md) — 86 سجل وفرة، مع التحقق من العلامات والاختيارات.
- [اختبارات P ونصف العمر للنحاس والفضة والذهب](./nuclear-isotope-audit/reports/2026-12-10_copper_P_half_life_exploratory_test.md)، [الفضة](./nuclear-isotope-audit/reports/2026-12-10_silver_P_half_life_comparison.md)، [الذهب](./nuclear-isotope-audit/reports/2026-12-10_gold_P_half_life_comparison.md) — مقارنة استكشافية على مخرجات NUBASE2020 v3.1.
- [اختبار المجموعة 10 (Ni/Pd/Pt)](./nuclear-isotope-audit/reports/2026-12-10_group10_Ni_Pd_Pt_P_stability_test.md) — مقارنة P مع A والتحقق المتقاطع على أنصاف الأعمار.
- [التحقق المحجوب P مقابل A](./nuclear-isotope-audit/reports/2026-12-10_leave_one_element_out_P_vs_A_validation.md) — اختبار تعميم على مستوى العنصر.

## 1. إطار المثلث الكوني

المسار: [`PROJECTS/triangle-framework/`](./triangle-framework/)

يحتوي على:
- الإصدارات المنفصلة: 6.5.0 و6.5.1 و6.5.2 و7.0 و8.0 و9.0 و10.0، مع الاحتفاظ بكل إصدار في مساره.
- التسليمات والتعليمات: [handover](./triangle-framework/handover/).
- تدقيقات الإصدارات: [version-audits](./triangle-framework/version-audits/).
- قواعد الاختبار والتعافي والمواد التاريخية: [recovery](./triangle-framework/recovery/)، [rules](./triangle-framework/rules/)، [tests](./triangle-framework/tests/).
- الصور والمواد المفاهيمية: [images](./triangle-framework/images/)، [conceptual-notes](./triangle-framework/conceptual-notes/).

**تنبيه الإصدارات:** لا تدمج قوانين أو بيانات أو نتائج إصدار في آخر. اقرأ وثيقة الإصدار المقصود وسجل مصدر كل قيمة. بعض الملفات تاريخية أو تجريبية.

التسليم الأحدث المسجل في الشجرة:
[`10.0/handover-2026-11-16/FOUNDATIONAL_CONSTITUTION_9.0_TO_10.0.md`](./triangle-framework/10.0/handover-2026-11-16/FOUNDATIONAL_CONSTITUTION_9.0_TO_10.0.md).

## 2. قاعدة Cosmic Triangle v1.0

المسار: [`PROJECTS/cosmic-triangle-framework/v1.0/`](./cosmic-triangle-framework/v1.0/)

تسليم 2026-11-16:
- [HANDOVER_README.md](./cosmic-triangle-framework/v1.0/handover-2026-11-16/HANDOVER_README.md)
- [OPEN_ISSUES.md](./cosmic-triangle-framework/v1.0/handover-2026-11-16/OPEN_ISSUES.md)
- [SUCCESSION_INSTRUCTIONS.md](./cosmic-triangle-framework/v1.0/handover-2026-11-16/SUCCESSION_INSTRUCTIONS.md)
- [elements_118.csv](./cosmic-triangle-framework/v1.0/handover-2026-11-16/elements_118.csv)
- [elements_118_recovered_from_csv.json](./cosmic-triangle-framework/v1.0/handover-2026-11-16/elements_118_recovered_from_csv.json)
- [excluded_elements.csv](./cosmic-triangle-framework/v1.0/handover-2026-11-16/excluded_elements.csv)

**تمييز مهم:** ملف JSON المسمى recovered_from_csv إعادة بناء من CSV، وليس استعادة للنص الأصلي المفقود. يوضح الملف ذلك في بياناته الوصفية.

## 3. مضاعفة الكتلة وهندسة العناصر

المسار: [`PROJECTS/element-mass-doubling/`](./element-mass-doubling/)

يضم تقارير التدقيق، بيانات الهندسة المشتقة، ملفات SVG/HTML، خريطة العناصر، وأطلس المثلثات. تقرير المهمة الأحدث:
[REPORT_TASK_Y_MASS_DOUBLING_AND_SC_2026-11-16.md](./element-mass-doubling/task-y/REPORT_TASK_Y_MASS_DOUBLING_AND_SC_2026-11-16.md).
- [اختبار القمم والهبوط في الكتلة الذرية مقابل Reset الصندوق](./element-mass-doubling/task-y/2026-12-05_atomic-mass-local-peaks-and-box-reset-test.md) — فحص 117 انتقالاً متتالياً للعناصر الـ118، وتحديد أن الهبوطات السبعة حدثت داخل الصناديق لا عند حدود إعادة الضبط.

**الحالة:** v6.1.1 محفوظة كما هي مع نتائج تشغيلها. ملف v6.2 المنفصل شُغّل بنجاح عبر GitHub Actions (20 اختباراً داخلياً)، ثم اكتمل تدقيق مستقل لـ3,557 نويدة AME2020 ومطابقة 3,557 حالة أرضية مع NUBASE2020. راجع [التدقيق الكامل](./nuclear-isotope-audit/reports/2026-12-08_AME2020_full_isotope_audit.md) و[تحليل عبور الصناديق](./nuclear-isotope-audit/reports/2026-12-08_AME2020_box_crossing_pattern_analysis.md). واختبار الطور [هنا](./nuclear-isotope-audit/reports/2026-12-08_box_boundary_phase_null_test.md)، وتدقيق الحالات غير الأرضية [هنا](./nuclear-isotope-audit/reports/2026-12-08_NUBASE2020_non_ground_state_box_audit.md). وسجل الأخطاء والقيود [هنا](./nuclear-isotope-audit/reports/2026-12-08_binary_box_issue_register.md).

## 4. محرك Prism

المسار: [`PROJECTS/prism-engine/`](./prism-engine/).

الإصدارات المحفوظة منفصلة: 6.3.0-beta و6.4.0-alpha وv5 وv6، مع مجلد مستقل للتشغيلات السابقة. توجد أيضاً نسخة تشغيل حديثة في جذر المستودع:
- [main.py](../main.py)
- [Run Prism Engine workflow](../.github/workflows/run.yml)

سير العمل مضبوط للتشغيل اليدوي؛ وجوده لا يعني أنه نُفّذ. لا تُسجّل نجاحاً أو مخرجات إلا من سجل GitHub Actions الفعلي.

## 5. فرضية رائق

المسار: [`PROJECTS/raiq/`](./raiq/).

ابدأ من [README.md](./raiq/README.md)، ثم overview وchangelog وsource-index. الأرشيف الخام والنسخ المشتقة للقراءة موجودة في مجلداتها. لا تستبدل الأصول بالنسخ المجمعة أو المجزأة.

## 6. أنظمة وأعمال أخرى في المستودع

- [Vision Bridge](../vision-bridge/README.md) و[`vision-bridge-android/`](../vision-bridge-android/) — التطبيق والجسر وملفات البناء.
- [CHRONO CROSS GPT](../CHRONO_CROSS_GPT_NOTEBOOK.md) — سجل المشروع ومتابعاته في ملفات الجذر، وسير العمل في `.github/workflows/`.
- [ARCHIVES](../ARCHIVES/) — مواد أرشيفية، ومنها مجموعة TAKKA_W_NOSS.

## 7. تدقيق النظائر النووية والطوبة والصندوق

- [مذكرة إعادة بناء حساب الصناديق — المعطيات والقواعد الحالية](./nuclear-isotope-audit/reports/2026-12-06_rebuild-rules-and-updated-brick-parameter.md) — المرجع الحالي لاستئناف الحسابات: تحديث القيم مع إبقاء بنية المعادلات، وتوثيق الأسئلة المفتوحة.

- [اختبار العشوائية المشروط لاصطفاف بواقي النظائر](./nuclear-isotope-audit/notebooks/isobar_brick_conditional_randomization.ipynb) — اختبار يحافظ على بنية كل مجموعة A ويقارن شبكتي 0.008u و0.016u؛ أُضيف دفتر التشغيل ولم تُسجّل نتيجة قبل التشغيل.


المسار: [`PROJECTS/nuclear-isotope-audit/`](./nuclear-isotope-audit/)

- [README.md](./nuclear-isotope-audit/README.md) — منهج تدقيق بيانات AME2020/NUBASE2020.
- [اختبار حدود صناديق Z](./nuclear-isotope-audit/reports/2026-12-04_z-boundaries-predictive-test.md) — فحص تنبؤي أولي للحدود الستة.
- [اختبار التراكم للطوبة ونصفها](./nuclear-isotope-audit/reports/2026-12-04_cumulative-brick-test.md) — تحليل التراكم داخل السلاسل النظائرية وعلاقته بطاقة فصل النيوترون.
- [اختبار تنبؤي خارج العينة لشبكة نصف الطوبة](./nuclear-isotope-audit/reports/2026-12-04_brick-vs-continuous-prediction.md) — مقارنة تنبؤية مع نموذج مستمر لطاقة فصل النيوترون.
- [اختبار نسبة النيوترونات N/A والعيب الكتلي](./nuclear-isotope-audit/reports/2026-12-04_n-over-a-and-mass-defect-box-test.md) — علاقة فائض النيوترونات بـ B/A واختبار إضافة حدود صناديق A.
- [تتبّع N/A وعيب الكتلة عبر مسارات سلاسل التحلل الأربع](./nuclear-isotope-audit/reports/2026-12-04_decay-path-n-over-a-and-binding-defect.md) — تتبع الفروع الغالبة للسلاسل الأربع وفصل أثر ألفا وبيتا−.
- [اختبار اصطفاف الطوبة عبر انتقالات ألفا وبيتا](./nuclear-isotope-audit/reports/2026-12-04_decay-transition-brick-grid-test.md) — فحص Q وتغير عيب الكتلة على شبكتي 0.008u و0.016u.

**الحالة:** بحث تجريبي مفتوح؛ لا يغيّر تعريف الطوبة أو حدود الصناديق ولا يثبت قانوناً فيزيائياً.

## 8. قاعدة تنظيم المستودع

1. لا تحذف أي أصل أو تستبدله لمجرد تشابه الاسم أو الحجم.
2. لا تدمج الإصدارات المختلفة ولا تنقل ملفات إصدار إلى مجلد إصدار آخر.
3. الملفات الكبيرة والمحادثات الخام تبقى محفوظة؛ أنشئ فهارس وروابط بدلاً من إعادة كتابة محتواها.
4. قبل أي نقل مادي، افحص الروابط الداخلية وسير العمل والبرامج التي تشير إلى المسار القديم.
5. الملفات غير المصنفة في جذر المستودع تبقى في مكانها مؤقتاً إلى أن يُحسم تصنيفها. هذا الفهرس يوضحها ولا يغيّر محتواها.
6. [INDEX.md](../INDEX.md) هو الفهرس العام، و[MANIFEST.json](../MANIFEST.json) هو جرد المسارات والأحجام ومعرّفات Git.


## 9. نموذج الصندوق الثنائي — مصدر v6.1.1

- [binary_box_model_v6_1_1.py](./element-mass-doubling/binary_box_model_v6_1_1.py) — نسخة مستقلة تضم قاعدة بيانات العناصر الـ118، الحسابات، اختبارات التحقق، تصدير CSV والرسوم. **نتائج تشغيل v6.1.1 أُنتجت بالفعل وفق تأكيد المستخدم؛ لا تصف هذه النسخة بأنها لم تُشغّل.** صُحح الاختبار الخامس إلى `A >= Z` حتى يقبل H-1؛ لم تتغير معادلات النموذج. تدقيق مصادر الكتل استعداداً لـv6.2 موثق في [تقرير AME2020](./nuclear-isotope-audit/reports/2026-12-07_v6_2_AME2020_selected_mass_source_audit.md).
- [binary_box_model_v6_2.py](./element-mass-doubling/binary_box_model_v6_2.py) — إصدار منفصل بكتل AME2020 وعدم يقينها وحقول NUBASE2020 T/dT؛ بياناته مضمنة، وفحوص البيانات الساكنة اكتملت، **لكن السكربت لم يُشغّل بعد**.
- [v6_2_data_contract.md](./element-mass-doubling/v6_2_data_contract.md) — عقد الحقول والمصادر والاختبارات المعتمدة لـv6.2.


### الذاكرة الرئيسية لقاعدة بيانات النظائر

- [ISOTOPE_DATABASE_MASTER_MEMORY.md](./nuclear-isotope-audit/ISOTOPE_DATABASE_MASTER_MEMORY.md) — مرجع الاستئناف الشامل لقواعد البيانات النووية وحالة الدفعات Z=1–60 والخطوة التالية CIAAW Z=41–60.
