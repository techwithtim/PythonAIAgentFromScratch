# التحقق النهائي للبحث العلمي — 29 نوفمبر 2026

**المتابعة الأحدث: نجحت إعادة الاختبار الأولى المصرّح بها، ونجحت ثلاث قراءات للسجل و242 اختبار انحدار. اكتملت الآن إجابة الأسئلة الستة عبر الدفعة الأصلية وإعادة واحدة مستقلة؛ الشروط الفنية جاهزة للمراجعة في PR بعد فحص الأسرار. لا دمج أو نشر.**

**الدفعة الأصلية، محفوظة للتاريخ:** 5 إجابات متحققة من 6 محاولات؛ فشل الاختبار الأول عند تعذّر تأكيد الميزانية. لم يُعد تلقائيًا، وتفاصيل الإعادة المصرّح بها لاحقًا في القسم 9. أرقام الأقسام 1–8 تخص الجولة الأصلية ولا تلغي أثر الفشل.

الفرع: `feature/scientific-search-upgrade`. جرى الاختبار على التعديلات المحلية القائمة، باستخدام LangChain AgentExecutor الحقيقي وأدواته وBM25 والتحقق الحالي من المراجع. لم يتغير كود التطبيق أو النموذج أو الأسعار أو الحدود أو النشر أثناء هذه المهمة.

هذه تجارب حية فعلية وليست محاكاة. تقييم الصلة اليدوي نوعي اعتمادًا على العنوان والملخص والبيانات المتاحة، وليس benchmark ذا حقيقة مرجعية محكمة. لم تُراجع الأوراق كاملة.

## 1. توثيق OpenAlex

نجح طلب بحث موثّق واحد بالمفتاح المحمّل عبر إعدادات التطبيق المحلية: **HTTP 200، خمس أوراق صالحة وخمسة ملخصات، 2.174 ثانية**. تحقق المشغّل من إدراج المفتاح في الطلب دون تسجيل قيمته. لم يستخدم نجاحًا مجهولًا كبديل. كل محاولات OpenAlex الست داخل المهام نجحت مع `authentication_configured=true`، وفق مسار REST الحالي. لم تُفتح Cloud Secrets ولم تُختبر مصادقة النسخة السحابية من داخلها؛ تحقق التشغيل الموثّق هنا محلي.

## 2. مقارنة المحاولات الست

| # | السؤال واللغة | تسلسل الأدوات | أوراق فريدة | ملخصات صالحة | مراجع مستخدمة | ثوانٍ | تكلفة USD | النتيجة |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Compare lexical, dense, and hybrid retrieval methods for RAG systems. — English | search_openalex → search_arxiv → search_paper_finder | غير مكتمل؛ ≥5 | 5 | 0 | 36.847 | 0.00085047 | فشل — سجل الميزانية غير متاح |
| 2 | What empirical evidence supports AI tutoring systems in higher education? — English | search_openalex → search_arxiv → search_paper_finder | 10 | 5 | 3 | 58.551 | 0.00123503 | مكتمل بقيود |
| 3 | What are the advantages and limitations of GraphRAG compared to traditional RAG? — English | search_openalex → search_arxiv | 5 | 5 | 5 | 16.067 | 0.00116391 | مكتمل بقيود |
| 4 | ما أحدث أساليب تحسين دقة استرجاع المعلومات خلال 2024–2026؟ — العربية | search_openalex → search_arxiv → search_paper_finder → search_semantic_scholar | 10 | 6 | 4 | 45.654 | 0.00180186 | مكتمل بقيود |
| 5 | ما تأثير الذكاء الاصطناعي التوليدي على تعلم البرمجة لدى طلاب الجامعات؟ — العربية | search_openalex → search_arxiv | 7 | 7 | 4 | 24.374 | 0.00132310 | نجاح |
| 6 | كيف يتم تقييم هلوسة نماذج اللغة الكبيرة، وما أبرز طرق تقليلها؟ — العربية | search_openalex → search_arxiv | 10 | 9 | 4 | 19.225 | 0.00155221 | نجاح |

الأزمنة لعمل CLI الفعلي لكل مهمة؛ لا تشمل فحوص التجهيز والمصالحة أو فترات المراجعة بين المهام. مجموعها **200.718 ثانية**. لا تعني حالة `success` تحققًا مستقلاً من كل ادعاء علمي.

## 3. الاعتمادية والتوقف والتعافي

بدأ OpenAlex أولًا في **6/6** محاولات. arXiv جاء بعده، وPaper Finder بعدهما عند استمرارية نقص الأدلة، وSemantic Scholar ظهر أخيرًا في الاختبار 4 فقط. لم يظهر Asta في أي تسلسل. هذه ملاحظة لست حالات وليست ضمانًا دائمًا لسلوك النموذج.

| الاختبار | المزود | الحالة | السجلات / الملخصات | الزمن بالثواني | رمز الخطأ |
| --- | --- | --- | --- | --- | --- |
| 1 | search_openalex | ok | 5 / 5 | 2.142 | — |
| 1 | search_arxiv | empty | 0 / 0 | 0.832 | — |
| 1 | search_paper_finder | ok | 5 / 0 | 21.071 | — |
| 2 | search_openalex | ok | 5 / 4 | 2.616 | — |
| 2 | search_arxiv | empty | 0 / 0 | 1.211 | — |
| 2 | search_paper_finder | ok | 5 / 1 | 35.578 | — |
| 3 | search_openalex | ok | 5 / 5 | 2.596 | — |
| 3 | search_arxiv | empty | 0 / 0 | 0.688 | — |
| 4 | search_openalex | ok | 5 / 5 | 1.687 | — |
| 4 | search_arxiv | empty | 0 / 0 | 0.919 | — |
| 4 | search_paper_finder | ok | 5 / 1 | 19.023 | — |
| 4 | search_semantic_scholar | error | 0 / 0 | 1.153 | rate_limited |
| 5 | search_openalex | ok | 5 / 5 | 1.745 | — |
| 5 | search_arxiv | ok | 2 / 2 | 0.643 | — |
| 6 | search_openalex | ok | 5 / 4 | 2.190 | — |
| 6 | search_arxiv | ok | 5 / 5 | 0.968 | — |

في الاختبار الأول ظهرت أيضًا `partial_response` و`connection_failed` في تفاصيل Paper Finder. رجعت خمس سجلات بيانات تعريفية دون ملخصات جديدة. بعد ذلك أوقف `cloud_budget_unavailable` استدعاء النموذج التالي. جميع الاستدعاءات الثلاثة السابقة مسوّاة، ولم تُعد المهمة. أكدت مصالحة قراءة لاحقة عودة السجل وتطابق الإنفاق وعدم وجود حجز جديد؛ أُكملت الأسئلة 2–6 فقط ضمن الإذن الأصلي، مع إعادة فحص الرصيد. لا يحدد الرمز سبب انقطاع السجل بدقة؛ لم يثبت عطل حساب أو تجاوز حدود.

انتهت المحاولات 2 و3 بقيود لأن arXiv أعاد نتائج فارغة. في 4 أعاد arXiv نتائج فارغة وSemantic Scholar تقييد طلبات. في 5 و6 نجح المزودان دون أخطاء. لم تُستدعَ جميع المصادر في كل مرة. البحث التكميلي كان مناسبًا لنقص التغطية أو الملخصات، لكن عودة عدد كافٍ لا تثبت وحدها كفاية الدليل.

## 4. جودة الأدلة والاستشهادات

اجتازت الإجابات الخمس المكتملة المدقق الحالي أثناء التنفيذ ثم إعادة تحقق محلية دون شبكة. الروابط ضمن الأدلة المسترجعة وترقيم الاستشهادات صالح. هذه صلاحية أصل المرجع والترقيم، وليست تحققًا مستقلاً من ادعاء المصدر أو قوة منهجه أو دعم كل جملة.

| # | سجلات صالحة قبل الدمج | أوراق فريدة | دمج مكرر | بلا ملخص | ملخصات مقتطعة | مراجع مستخدمة | مواضع استشهاد رقمية |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 10 | ≥5؛ غير مكتمل | غير محفوظ | غير محفوظ | غير محفوظ | 0 | 0 |
| 2 | 10 | 10 | 0 | 5 | 1 | 3 | 3 |
| 3 | 5 | 5 | 0 | 0 | 0 | 5 | 9 |
| 4 | 10 | 10 | 0 | 4 | 1 | 4 | 5 |
| 5 | 7 | 7 | 0 | 0 | 1 | 4 | 4 |
| 6 | 10 | 10 | 0 | 1 | 0 | 4 | 4 |

«قبل الدمج» يحصي سجلات PaperRecord الصالحة المعادة من المحولات، وليس كل صف خام أو صف غير صالح أعاده API. الاقتطاع يشمل علم المصدر أو الاقتصار على 2,200 حرف للنموذج. لم تظهر عمليات دمج في المهام الخمس المكتملة؛ إزالة التكرار متحققة باختبارات الانحدار، لا بمثال حي مكرر في هذه الدفعة.

### الاختبار 1

لم تُنتج إجابة نهائية. أوقف التطبيق المحاولة عند تعذّر تأكيد سجل الميزانية قبل الاستدعاء التالي. لا يوجد تقييم لاكتمال المقارنة أو صحة الادعاءات.

### الاختبار 2

الإجابة تميز بين الآراء والجدوى والدراسة الاستكشافية وبين التحسن السببي في التحصيل. لا تستخرج حجم أثر غير متاح. لم يُسترجع دليل مضبوط قوي لتعميم فعالية التدريس الجامعي؛ هذا نقص تغطية ولا يثبت غياب هذه الدراسات من الأدبيات. تجاهل النموذج الدراسة منخفضة الصلة ذات الرتبة الخامسة، لكنه استشهد بورقة تصميم نظام مع التنبيه إلى ضعف دليلها.

الاستعلامات الفعلية التي صاغها الوكيل:

- `empirical evaluation AI tutoring systems higher education learning outcomes university students`
- `AI tutoring higher education empirical study learning outcomes LLM tutor university students`
- `university AI tutoring system controlled experiment student learning outcomes higher education`

المراجع المستخدمة:

1. [Perceptions and Use of AI Chatbots among Students in Higher Education: A Scoping Review of Empirical Studies](https://doi.org/10.3390/educsci14080922)
2. [AI-Tutoring in Software Engineering Education](https://doi.org/10.1145/3639474.3640061)
3. [Empowering Education by Developing and Evaluating Generative AI-Powered Tutoring System for Enhanced Student Learning](https://doi.org/10.36548/jaicn.2024.3.003)

### الاختبار 3

مقارنة مفيدة بين البنية الرسومية وRAG التقليدي، مع فصل الاستنتاج العملي عن النتيجة التجريبية. أوضحت أن التفوق ليس عامًا وأن الدراسة الإيجابية تقارن بخط أساس naive RAG. المراجعتان العامتان بقيتا متاحتين في الرتبتين الرابعة والخامسة، بينما بدأت الإجابة بالدراسة المقارنة ذات الرتبة الثالثة.

الاستعلامات الفعلية التي صاغها الوكيل:

- `GraphRAG knowledge graph retrieval augmented generation traditional RAG advantages limitations evaluation`
- `GraphRAG compared with vanilla RAG limitations graph construction cost multi-hop retrieval benchmark`

المراجع المستخدمة:

1. [Document GraphRAG: Knowledge Graph Enhanced Retrieval Augmented Generation for Document Question Answering Within the Manufacturing Domain](https://doi.org/10.3390/electronics14112102)
2. [Graph Retrieval-Augmented Generation: A Survey](https://doi.org/10.1145/3777378)
3. [Retrieval-Augmented Generation with Graphs (GraphRAG)](http://arxiv.org/abs/2501.00309)
4. [When to use Graphs in RAG: A Comprehensive Analysis for Graph Retrieval-Augmented Generation](https://proceedings.iclr.cc/paper_files/paper/2026/hash/6c9e01d6cefbbf4cdd265032550e767f-Abstract-Conference.html)
5. [GraphRAG-Bench: Challenging Domain-Specific Reasoning for Evaluating Graph Retrieval-Augmented Generation](http://arxiv.org/abs/2506.02404)

### الاختبار 4

فهم السؤال العربي وصاغ أربع استعلامات أكاديمية إنجليزية. كل الأوراق الخمس العليا من 2026؛ أوضحت الإجابة أن التغطية لا تكفي لأعمال 2024–2025 ولا لمراجعة شاملة. فرّقت بين جودة إجابة RAG المالية ودقة الاسترجاع، وبين المقاييس والمجالات المختلفة. الأمثلة الرقمية 33.5% و49.0% و31% موجودة في الملخصات المسترجعة؛ ليست نتيجة تحقق مستقل من التجارب.

الاستعلامات الفعلية التي صاغها الوكيل:

- `information retrieval accuracy improvement methods 2024 2025 2026 dense retrieval reranking query expansion`
- `information retrieval 2024 2025 dense retrieval hybrid search reranking query expansion`
- `2024 2025 information retrieval dense hybrid retrieval reranking query expansion`
- `2024 information retrieval hybrid retrieval reranking query expansion accuracy`

المراجع المستخدمة:

1. [Enhancing Financial Report Question-Answering: A Retrieval-Augmented Generation System with Reranking Analysis](https://doi.org/10.1109/icecet65726.2026.11632928)
2. [Hybrid Neural Retrieval with Generative Query Refinement for Quranic Passage Retrieval](https://doi.org/10.1109/imsa70415.2026.11700246)
3. [RANKVIDEO: Reasoning Reranking for Text-to-Video Retrieval](http://arxiv.org/abs/2602.02444)
4. [Retrieval Grounding Latent Reasoning for Dense Retrieval](https://arxiv.org/abs/2608.14107)

### الاختبار 5

إجابة عربية مباشرة، فرقت بين تجربة صغيرة ذات مجموعة مقارنة، وآراء طلاب ومقابلات، ومخاطر تصحيح الشيفرة. لم تعمم السببية أو الأثر طويل المدى. استخدمت دراسة تصحيح أخطاء AI المفيدة رغم عدم وجودها ضمن الخمس الأعلى، ما يثبت بقاء الأدلة خارج top-five متاحة للتركيب.

الاستعلامات الفعلية التي صاغها الوكيل:

- `generative AI programming education university students learning programming`
- `generative AI programming education university students learning outcomes ChatGPT`

المراجع المستخدمة:

1. [The effect of generative artificial intelligence (AI)-based tool use on students' computational thinking skills, programming self-efficacy and motivation](https://doi.org/10.1016/j.caeai.2023.100147)
2. [Augmented intelligence in programming learning: Examining student views on the use of ChatGPT for programming learning](https://doi.org/10.1016/j.chbah.2023.100005)
3. [Programming education and learner motivation in the age of generative AI: student and educator perspectives](https://doi.org/10.1108/ils-10-2023-0163)
4. [Integrating Generative AI into Programming Education: Student Perceptions and the Challenge of Correcting AI Errors](https://doi.org/10.1007/s40593-025-00496-4)

### الاختبار 6

غطت التقييم والتخفيف والمقاييس والامتناع، وميزت الأدلة الأولية. معظم التفاصيل مستندة إلى الملخصات، لكن الفقرة العامة عن تصميم التقييم والتدقيق البشري وبعض النصائح التشغيلية بلا استشهاد قريب لكل ادعاء. ذكر TruthfulQA موجود في مراجعة المصدر [3]، بينما الإحالة القريبة [1] تخص HaluEval وحده؛ مثال على فرق أصل المرجع عن دقة موضع دعمه. استخدمت الإجابة HaluEval وورقة المقارنة الهجينة خارج أعلى خمس توصيات.

الاستعلامات الفعلية التي صاغها الوكيل:

- `large language model hallucination evaluation mitigation survey factuality benchmarks`
- `large language model hallucination evaluation factuality benchmarks mitigation retrieval augmented generation`

المراجع المستخدمة:

1. [HaluEval: A Large-Scale Hallucination Evaluation Benchmark for Large Language Models](https://doi.org/10.18653/v1/2023.emnlp-main.397)
2. [Hybrid Retrieval for Hallucination Mitigation in Large Language Models: A Comparative Analysis](http://arxiv.org/abs/2504.05324v1)
3. [Survey and analysis of hallucinations in large language models: attribution to prompting strategies or model behavior](https://doi.org/10.3389/frai.2025.1622292)
4. [THaMES: An End-to-End Tool for Hallucination Mitigation and Evaluation in Large Language Models](http://arxiv.org/abs/2409.11353v3)

## 5. تقييم BM25 القائم

أُعيد حساب الترتيب محليًا بالدالة الأصلية نفسها وبالاستعلامات المسجلة، وطابق أعلى خمس أوراق محفوظة في المهام المكتملة. بقيت معرّفات P ثابتة بين مراحل البحث. تحقق أيضًا تقديم السجلات ذات الملخصات على السجلات بلا ملخص، دون حذف الأخيرة من تجمع المرشحين.

### الاختبار 1 — تقييم غير مكتمل

حفظت آثار التنفيذ آخر ترتيب: `P5 → P1 → P2 → P4 → P3`. لا يحفظ مخطط JSONL العناوين أو الملخصات. تعثّر أيضًا snapshot الذي يجريه مشغّل الاختبار بعد خروج CLI قبل حفظ كامل سياق المرشحين؛ لذلك أُصلحت مقاييس المحاولة من أثرها وسجل Supabase، دون تخمين بيانات الورقة أو إعادة البحث. لا يمكن إصدار تقييم دلالي موثوق لخمس أوراق هذه المحاولة أو عدّ كل البيانات التعريفية الفريدة. هذه فجوة في أدلة مشغّل التحقق، لا دليل على عطل BM25.

| الرتبة | المعرف | العنوان/السنة/النوع | الصلة |
| --- | --- | --- | --- |
| 1 | P5 | غير محفوظة في أثر المحاولة | غير مقيمة |
| 2 | P1 | غير محفوظة في أثر المحاولة | غير مقيمة |
| 3 | P2 | غير محفوظة في أثر المحاولة | غير مقيمة |
| 4 | P4 | غير محفوظة في أثر المحاولة | غير مقيمة |
| 5 | P3 | غير محفوظة في أثر المحاولة | غير مقيمة |

### الاختبار 2 — أعلى خمس توصيات

| الرتبة | المعرف | العنوان | السنة | نوع النشر كما ورد | الصلة | التفسير |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | P4 | [AI-Tutoring in Software Engineering Education](https://doi.org/10.1145/3639474.3640061) | 2024 | conference-paper | عالية | دراسة حالة جامعية مباشرة عن AI tutor في منصة تقييم برمجة؛ استكشافية وليست تجربة مضبوطة. |
| 2 | P2 | [Empowering Education by Developing and Evaluating Generative AI-Powered Tutoring System for Enhanced Student Learning](https://doi.org/10.36548/jaicn.2024.3.003) | 2024 | article | متوسطة | تصميم وتطوير نظام تدريس؛ الملخص لا يثبت أنه يقيس تحسن تعلم جامعي مقارنًا. |
| 3 | P1 | [Impact of AI Tutoring Systems on Student Learning Outcomes](https://doi.org/10.56975/ijvra.v4i6.708452) | 2026 | article | متوسطة | مراجعة عامة بمطالبات عن نتائج التعلم؛ لا يحدد الملخص تدخلًا جامعيًا مضبوطًا. |
| 4 | P3 | [Perceptions and Use of AI Chatbots among Students in Higher Education: A Scoping Review of Empirical Studies](https://doi.org/10.3390/educsci14080922) | 2024 | article | متوسطة | 24 دراسة تجريبية عن استخدام وآراء الطلاب؛ سياق مفيد لا يساوي أثر التدريس على التحصيل. |
| 5 | P5 | [AI-assisted history education in China: a secondary evidence map of psychological antecedents and learning outcomes](https://doi.org/10.3389/fpsyg.2026.1956962) | 2026 | unknown; peer review not verified | منخفضة | خريطة أدلة عن تعليم التاريخ في الصين ومراحل غير جامعية؛ تشابه كلمات التعليم والنتائج لا يطابق AI tutoring الجامعي. |

### الاختبار 3 — أعلى خمس توصيات

| الرتبة | المعرف | العنوان | السنة | نوع النشر كما ورد | الصلة | التفسير |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | P4 | [GraphRAG-Bench: Challenging Domain-Specific Reasoning for Evaluating Graph Retrieval-Augmented Generation](http://arxiv.org/abs/2506.02404) | 2025 | preprint | متوسطة | معيار لقياس استدلال GraphRAG؛ سياق تقييم قوي، لكن الملخص لا يقدّم مقارنة مباشرة مكتملة مع RAG التقليدي. |
| 2 | P3 | [When to use Graphs in RAG: A Comprehensive Analysis for Graph Retrieval-Augmented Generation](https://proceedings.iclr.cc/paper_files/paper/2026/hash/6c9e01d6cefbbf4cdd265032550e767f-Abstract-Conference.html) | 2026 | conference-paper | عالية | يقارن متى تفيد الرسوم ومتى يقل الأداء عن RAG التقليدي؛ يطابق المقارنة المطلوبة. |
| 3 | P5 | [Document GraphRAG: Knowledge Graph Enhanced Retrieval Augmented Generation for Document Question Answering Within the Manufacturing Domain](https://doi.org/10.3390/electronics14112102) | 2025 | article | عالية | دراسة مقارنة مباشرة مع naive RAG، مع مكاسب متعددة الخطوات؛ النطاق صناعي وخط الأساس محدود. |
| 4 | P2 | [Graph Retrieval-Augmented Generation: A Survey](https://doi.org/10.1145/3777378) | 2025 | article | متوسطة | مراجعة واسعة للمكونات والتطبيقات والتحديات؛ سياق للمزايا والقيود دون حجم أثر مقارن واضح في الملخص. |
| 5 | P1 | [Retrieval-Augmented Generation with Graphs (GraphRAG)](http://arxiv.org/abs/2501.00309) | 2025 | preprint | متوسطة | مراجعة عامة لهندسة GraphRAG وتخصيص المجالات؛ داعمة وليست تجربة مقارنة مباشرة. |

### الاختبار 4 — أعلى خمس توصيات

| الرتبة | المعرف | العنوان | السنة | نوع النشر كما ورد | الصلة | التفسير |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | P2 | [Enhancing Financial Report Question-Answering: A Retrieval-Augmented Generation System with Reranking Analysis](https://doi.org/10.1109/icecet65726.2026.11632928) | 2026 | conference-paper | متوسطة | تطبيق حديث لإعادة الترتيب؛ التحسن المقاس أساسًا جودة إجابة RAG المالية لا دقة الاسترجاع العامة. |
| 2 | P5 | [Hybrid Neural Retrieval with Generative Query Refinement for Quranic Passage Retrieval](https://doi.org/10.1109/imsa70415.2026.11700246) | 2026 | conference-paper | عالية | استرجاع هجين وتنقيح استعلامات وإعادة ترتيب، مع مقاييس استرجاع مباشرة؛ المجال قرآني متخصص. |
| 3 | P1 | [RANKVIDEO: Reasoning Reranking for Text-to-Video Retrieval](http://arxiv.org/abs/2602.02444) | 2026 | preprint | عالية | إعادة ترتيب حديثة لاسترجاع الفيديو ومقياس nDCG؛ مسودة ونطاق متعدد الوسائط. |
| 4 | P4 | [Retrieval Grounding Latent Reasoning for Dense Retrieval](https://arxiv.org/abs/2608.14107) | 2026 | preprint | عالية | تحسين تمثيل الاسترجاع الكثيف مع استدلال؛ يطابق منهجًا حديثًا في 2026، لكن حجم الأثر غير مفصل. |
| 5 | P6 | [Biomedical retrieval-augmented generation for relation classification](https://doi.org/10.3389/frma.2026.1919972) | 2026 | unknown; peer review not verified | منخفضة | المهمة تصنيف علاقات طبية، ومقياسها F1؛ الاسترجاع عامل مساعد وليس موضوع تقييم دقة الاسترجاع المطلوبة. |

### الاختبار 5 — أعلى خمس توصيات

| الرتبة | المعرف | العنوان | السنة | نوع النشر كما ورد | الصلة | التفسير |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | P3 | [The effect of generative artificial intelligence (AI)-based tool use on students' computational thinking skills, programming self-efficacy and motivation](https://doi.org/10.1016/j.caeai.2023.100147) | 2023 | article | عالية | تجربة pre/post بمجموعتي مقارنة و45 طالبًا جامعيًا في البرمجة؛ مباشرة مع حجم عينة صغير. |
| 2 | P6 | [Could ChatGPT get an Engineering Degree? Evaluating Higher Education Vulnerability to AI Assistants](http://arxiv.org/abs/2408.11841v2) | 2024 | preprint; publication status not verified | متوسطة | يقيس قدرة AI على اجتياز تقييمات STEM؛ يفيد مخاطر التقييم ولا يقيس تعلم البرمجة لدى الطلاب مباشرة. |
| 3 | P1 | [Programming education and learner motivation in the age of generative AI: student and educator perspectives](https://doi.org/10.1108/ils-10-2023-0163) | 2024 | article | عالية | مقابلات واستطلاع في جامعة تقنية عن دافعية تعلم البرمجة؛ مباشر مع قيود الآراء والعينة. |
| 4 | P5 | [Generative AI in University Programming Courses](https://doi.org/10.52731/liir.v007.482) | 2026 | article | عالية | استطلاع في مقرر برمجة جامعي عن الاستعمال والتقييم؛ مباشر لكنه ليس أثرًا سببيًا على التعلم. |
| 5 | P2 | [Augmented intelligence in programming learning: Examining student views on the use of ChatGPT for programming learning](https://doi.org/10.1016/j.chbah.2023.100005) | 2023 | article | عالية | دراسة 41 طالبًا في البرمجة لثمانية أسابيع؛ فوائد وقيود مصرح بها كآراء لا كاختبار تحصيل مستقل. |

### الاختبار 6 — أعلى خمس توصيات

| الرتبة | المعرف | العنوان | السنة | نوع النشر كما ورد | الصلة | التفسير |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | P2 | [Survey and analysis of hallucinations in large language models: attribution to prompting strategies or model behavior](https://doi.org/10.3389/frai.2025.1622292) | 2025 | review | عالية | مراجعة وتحليل لاختبار الهلوسة واستراتيجيات التوجيه؛ يغطي التقييم والتخفيف. |
| 2 | P9 | [Confidence-Aware Routing for Large Language Model Reliability Enhancement: A Multi-Signal Approach to Pre-Generation Hallucination Mitigation](http://arxiv.org/abs/2510.01237v1) | 2025 | preprint; publication status not verified | متوسطة | أسلوب توجيه حسب الثقة مع مقاييس تجريبية؛ مفيد للتكميل لكنه مسودة لنهج محدد. |
| 3 | P1 | [A Survey on Hallucination in Large Vision-Language Models](http://arxiv.org/abs/2402.00253) | 2024 | preprint | متوسطة | يركز على النماذج البصرية اللغوية؛ سياق مجاور أضيق من السؤال العام عن LLMs. |
| 4 | P6 | [THaMES: An End-to-End Tool for Hallucination Mitigation and Evaluation in Large Language Models](http://arxiv.org/abs/2409.11353v3) | 2024 | preprint; publication status not verified | عالية | إطار يجمع التقييم وRAG وICL وPEFT مع اختلاف النتائج بين النماذج. |
| 5 | P3 | [A Comprehensive Survey of Hallucination Mitigation Techniques in Large Language Models](http://arxiv.org/abs/2401.01313) | 2024 | preprint | عالية | مراجعة واسعة لتقنيات التخفيف وتصنيفها؛ مرجع مباشر للقسم المتعلق بتقليل الهلوسة. |

### حكم الترتيب

من أصل **25** موضعًا أمكن تقييمها: **13 عالية الصلة، 10 متوسطة، 2 منخفضة**. هذا حكم مراجع نوعي وليس precision معيارية أو تحققًا من الصحة العلمية.

المراجعات الواسعة لم تُستبعد: ظهرت في GraphRAG بالرتبتين 4 و5، وفي الهلوسة بالرتبتين 1 و5. لكن دراسات متخصصة أو ورقة معيار يمكن أن تتقدم عليها. في السؤال 2 تقدمت ورقة تصميم وورقة مطالبات عامة على المراجعة المرتبطة بطلاب الجامعات، رغم أن السؤال يطلب دليلًا تجريبيًا.

وصلت أوراق متأخرة من مزودين ثانويين إلى القمة: P6 من arXiv جاءت ثانية في السؤال 5، وP9 جاءت ثانية في 6؛ وفي 2 و4 دخل مرشح Paper Finder ضمن الخمس العليا. بعض هذه الإضافات مفيد سياقيًا وبعضها ضعيف الصلة، ولذلك فالقدرة على الدخول إلى التوصيات ليست دليل جودة بحد ذاتها.

بقيت الأدلة المفيدة خارج top-five متاحة: استُخدمت دراسة تصحيح الشيفرة في 5، وHaluEval ودراسة المقارنة الهجينة في 6. لم تعتمد الإجابات على أعلى خمس وحدها. السجلات بلا ملخص بقيت محفوظة كبيانات تعريفية، لكنها غير صالحة لاستخلاص نتائج. لا توفر العينة الحية اختبارًا مضبوطًا لكل نقص ممكن في المؤلفين أو السنة؛ تغطي المجموعة المحلية قبول بيانات ناقصة صالحة وإزالة التكرار وهوية المصدر.

**القرار: إبقاء BM25 دون تعديل في هذه المرحلة، وقبول مبدئي مشروط لمساعد يراجع الملخصات، لا اعتماد بحثي نهائي.** الأدلة المباشرة متاحة غالبًا، وقد تجنب النموذج المرشحين المنخفضين. لا تبرر هذه العينة وحدها إضافة Cohere أو نموذج embeddings أو خدمة مدفوعة. تبقى أولوية التحقق التشغيلي وإكمال المهمة المتوقفة. يمكن لمهمة مستقبلية معتمدة اختبار تمييز الدراسة التجريبية من التصورات، وملاءمة المجال، ونطاق السنوات، على مجموعة صغيرة ذات تقييم بشري، قبل تعقيد الخوارزمية.

## 6. الميزانية والأمان

| # | استدعاءات النموذج | إدخال | إدخال مخبأ | إخراج | USD | حجز جديد غير محسوم |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 3 | 13923 | 6487 | 84 | 0.00085047 | 0 |
| 2 | 4 | 22303 | 13603 | 458 | 0.00123503 | 0 |
| 3 | 3 | 15515 | 8301 | 719 | 0.00116391 | 0 |
| 4 | 5 | 36768 | 26416 | 1005 | 0.00180186 | 0 |
| 5 | 3 | 16836 | 8100 | 737 | 0.00132310 | 0 |
| 6 | 3 | 16963 | 7351 | 1035 | 0.00155221 | 0 |

الإجمالي: **21 استدعاء، 122,308 توكن إدخال، 70,258 مخبأة ضمن الإدخال، 4,038 توكن إخراج، $0.00792658**. هذه تكلفة محسوبة من usage الفعلي بأسعار التطبيق، وليست مراجعة لفاتورة المزود. كل مهمة دون $0.03 والإجمالي دون $0.18.

| البيان | قبل الدفعة | بعد الدفعة |
| --- | --- | --- |
| استدعاءات السجل | 448 | 469 |
| إنفاق اليوم USD | 0.00345670 | 0.01138328 |
| إجمالي المشروع USD | 0.12861192 | 0.13653850 |
| حجز تاريخي غير محسوم USD | 0.00274225 | 0.00274225 |

فرق إنفاق اليوم والمشروع يساوي مجموع تكاليف المهام الست تمامًا، وفرق الاستدعاءات يساوي 21. لا حجوزات جديدة غير محسومة. الحجز التاريخي باقٍ محسوبًا ولم يُحذف أو يُصفّر. المتبقي بعد الدفعة: **$0.28861672 يوميًا و$4.86346150 للمشروع**.

لم تتغير حدود الإنفاق أو إعدادات Supabase. استخدم المشغّل سجل Supabase نفسه عبر ربط خلفية السجل في ذاكرة عملية الاختبار؛ بقي الحجز والتسوية وGuardedChatOpenAI بلا تجاوز أو تعديل. لم يُستخدم UsageLedger المحلي لحساب الإنفاق. لم تحدث إعادة مدفوعة: ستة task IDs لستة أسئلة مختلفة، والأول لم يُعد.

## 7. الانحدار وسلامة الملفات

المجموعة الكاملة بعد انتهاء الاختبارات الحية: **242 ناجحة، صفر فشل، 36.382 ثانية**. تشمل الأولوية الموجهة بالمحاكاة، وتعطيل Asta حتى مع وجود مفتاح، وExa والويب، والمراجع، وBM25، وإزالة التكرار، والسحابة والميزانية. تحذيرات Streamlit في وضع الاختبار متوقعة. ليست هذه تجربة jailbreak حية.

طابقت بصمات ملفات التنفيذ قبل الاختبارات وبعدها: main.py وtools.py وscientific_tools.py وscientific_evidence.py وmcp_client.py وresearch_models.py وbudget.py وcloud_budget.py وtracing.py، وكذلك agent_spec.md وcost_analysis.md. التغييرات المحلية السابقة للترقية بقيت كما كانت. الملف العام الجديد الوحيد في هذه المهمة هو هذا التقرير؛ المشغلات والبيانات الخام داخل .runtime المستثنى من Git.

فحص الأسرار: راجع ملف safety_audit.json المحلي لنتيجة المقارنة الدقيقة بالقيم المهيأة دون تسجيلها. لا يتضمن هذا التقرير مفاتيح أو أسرارًا أو سجلات خامًا. لم تُفتح ملفات إعدادات الأسرار يدويًا ولم تُضمّن في Git.

إعادة اختبارات الانحدار فقط:

```powershell
.\.venv\Scripts\python.exe -X utf8 -B -m unittest discover -s tests -q
```

## 8. قرار الجولة الأصلية بشأن الجاهزية وGitHub — تاريخي

**لا أوصي باعتماد النشر النهائي بهذه الدفعة وحدها:** هناك اختبار حي فاشل وفجوة جزئية في أدلة ترتيبه. توثيق OpenAlex والضوابط والمراجع والانحدار نجحت، وخمس إجابات مفيدة متحققة، لكن يجب اعتماد متابعة مستقلة للتحقق من ثبات الوصول إلى سجل الميزانية وإعادة السؤال الأول فقط بإذن جديد. لم يُشخّص أصل انقطاع السجل أو تُنفذ تغييرات إصلاحية في هذه المهمة.

الأولوية محفوظة OpenAlex → arXiv → Paper Finder → Semantic Scholar، وAsta معطّل. لم تتغير قواعد الاستشهاد أو لغة التنبيهات. تبقى التنبيهات العربية في الإجابات الإنجليزية قيدًا معلومًا؛ تتطابق لغة أجسام الإجابات الخمس مع الأسئلة.

**في نهاية الجولة الأصلية لم يُنشأ commit أو push أو PR** لأن شرط نجاح التحقق الكامل لم يتحقق حينها؛ قرار المتابعة الأحدث في القسم 9. لم يُمس main ولم يحدث دمج أو نشر. لا تتطلب النتائج إضافة reranker أو خدمة جديدة. أي إعادة مدفوعة أو تحسين يحتاج موافقة المستخدم.

## أدلة محلية غير مرفوعة

- .runtime/final_validation_20261129/openalex_auth.json — التحقق الموثّق الوحيد.
- .runtime/final_validation_20261129/reconciliation.json — مصالحة المحاولة الأولى.
- .runtime/final_validation_resume_20261129/status.json — المقاييس والمرشحون والإجابات للدفعة.
- .runtime/final_validation_resume_20261129/audit.json — إعادة التحقق والمصالحة المحلية.
- .runtime/final_validation_resume_20261129/safety_audit.json — فحص الأسرار وعدم تغيير الكود.

| # | task_id | ملف الأثر |
| --- | --- | --- |
| 1 | 270e722a81d14870bac8c14676ba75d9 | .runtime/traces/270e722a81d14870bac8c14676ba75d9.jsonl |
| 2 | a0cb55952e0e48f3a8ade3deb1e854a0 | .runtime\traces\a0cb55952e0e48f3a8ade3deb1e854a0.jsonl |
| 3 | 05c19517b6434a95b11c6459ddfc24e4 | .runtime\traces\05c19517b6434a95b11c6459ddfc24e4.jsonl |
| 4 | deb14d0962794d65936ee767cf07a893 | .runtime\traces\deb14d0962794d65936ee767cf07a893.jsonl |
| 5 | 571201ee04324440ae1016f6a03a8f47 | .runtime\traces\571201ee04324440ae1016f6a03a8f47.jsonl |
| 6 | f2e0958de71b40a6a39ac89bde747368 | .runtime\traces\f2e0958de71b40a6a39ac89bde747368.jsonl |

## نتيجة فحص الأسرار المحلي

لم تُعثر على أي من القيم السرية المهيأة في 34 ملفًا من آثار التحقق والتقرير وآثار المهام الست. بقيت بصمات ملفات التنفيذ مطابقة. الفحص يخص هذه المهمة ولا يشمل المحادثة أو تاريخ Git أو ملفات تشغيل قديمة. لم تُطبع قيم المفاتيح أو تُضمّن في التقرير.

## 9. متابعة مستقلة: موثوقية الميزانية وإعادة الاختبار المصرّح بها

### 9.1 التحقيق وحدود الاستنتاج

راجعنا SupabaseLedger._rpc والحجز والتسوية والأثر الأصلي والمصالحة. يُستخدم HTTPS ثابت، وتحقق إعدادات السقف والمخطط، ومهل اتصال/قراءة (5، 15) ثانية، وحد رد 65,536 بايت، ومنع التحويل وإعادة المحاولة التلقائية. فشل تأكيد السجل يمنع استدعاء النموذج ولا ينقل الإنفاق إلى سجل محلي. لا يوجد عيب كود مثبت يبرر تعديل العميل.

سبب التعثر السابق **لم يُثبت بدقة**: الرمز الآمن cloud_budget_unavailable يدمج أخطاء الشبكة والمهلة وHTTP/تحليل الرد، ولا يحفظ الأثر القديم تفاصيل كافية للتمييز بينها. سبق التعثرَ connection_failed في Paper Finder. نجاح المصالحة والقراءات الحالية يجعل العطل العابر احتمالًا معقولًا، لا تشخيصًا يقينيًا. لم تُنفّذ تغييرات تخمينية في كود الاتصال أو الحماية.

| قراءة ما قبل الاختبار | HTTP | الزمن بالثواني | عدد استدعاءات السجل | تكلفة المهمة القديمة USD | حجز تاريخي USD |
| --- | --- | --- | --- | --- | --- |
| 1 | 200 | 1.535 | 469 | 0.00085047 | 0.00274225 |
| 2 | 200 | 0.645 | 469 | 0.00085047 | 0.00274225 |
| 3 | 200 | 0.811 | 469 | 0.00085047 | 0.00274225 |

نجحت القراءات الثلاث دون إعادة، بأرصدة متطابقة مع الجولة السابقة. وأثناء الفحص وإعادة الاختبار نجحت **18 عملية ميزانية** بـHTTP 200، مع بقاء معالجة الرد والحجز والتسوية الأصلية. لم يتغير أسلوب الاتصال في التطبيق؛ مراقبة الاختبار مرّرت الطلبات إلى Session.post الأصلي دون تغيير المهل أو المحاولات أو TLS. هذه نافذة تحقق محدودة، وليست ضمان توفر مستقبلي أو اختبار ضغط.

### 9.2 فصل المحاولة الفاشلة عن الإعادة

| المحاولة | task_id | النتيجة | استدعاءات نموذج | الزمن | USD |
| --- | --- | --- | --- | --- | --- |
| الأصلية | 270e722a81d14870bac8c14676ba75d9 | توقفت عند تعذر تأكيد الميزانية؛ بلا إجابة نهائية | 3 | 36.847 ثانية | 0.00085047 |
| الإعادة المصرّح بها | 6aed1fe8d27d4ef18f947701f9b41784 | success؛ إجابة متحققة | 4 | 40.753 ثانية | 0.00169428 |

لم تُكرر الأسئلة الخمسة المكتملة. الإعادة المدفوعة الوحيدة تخص السؤال: **Compare lexical, dense, and hybrid retrieval methods for RAG systems.** أُجريت بعد نجاح بوابة القراءات، بمجلد محاولة وعلامة منع تكرار مستقلين. بقيت جميع حدود الإنفاق الأصلية كما هي.

تسلسل الأدوات: `search_openalex → search_arxiv → search_paper_finder`. بدأ OpenAlex أولًا ولم يُستدعَ Asta أو Semantic Scholar.

| المزود | الحالة | سجلات / ملخصات | الثواني | خطأ |
| --- | --- | --- | --- | --- |
| search_openalex | ok | 5 / 4 | 1.950 | — |
| search_arxiv | ok | 2 / 2 | 0.782 | — |
| search_paper_finder | ok | 5 / 2 | 17.246 | — |

استرجعت المحولات **12 سجلًا صالحًا قبل الدمج، و12 ورقة فريدة، و8 ملخصات**. لا تكرارات مدمجة، و4 سجلات بلا ملخص، و2 ملخصات مقتطعة وفق حدود الأدلة. استُخدمت ثلاثة مراجع. أُعيد التحقق محليًا من الأصل والترقيم ومعرّفات المصادر دون شبكة.

الاستعلامات الفعلية:

- `RAG retrieval lexical dense hybrid search retrieval augmented generation`
- `RAG lexical dense hybrid retrieval BM25 semantic retrieval`
- `lexical dense hybrid retrieval BM25 embeddings RAG retrieval comparison`

### 9.3 جودة الإجابة النهائية

غطت الإجابة الطرق الثلاث، وفصلت مطابقة الكلمات عن التمثيلات الدلالية والدمج، وقارنت جودة الترتيب بالتغطية والاسترجاع. استندت الأرقام 0.916 مقابل 0.799 وRecall@100=0.997 إلى الملخص المقارن المسترجع، مع التنبيه إلى خصوصية المهمة. قابلت ذلك بنتيجة مجال التأمين ومثال PDF فرنسي لم يتفوق فيه الدمج البسيط على BM25. أوضحت حدود التعميم وحالة المسودة. الشرح العملي الأول وبعض نصائح الاختيار ليسا موثقين جملة بجملة؛ اجتياز الاستشهادات يثبت أصلها وترقيمها ولا يضمن كل ادعاء.

المراجع المستخدمة:

- [Evaluating Lexical, Dense, and Hybrid Retrieval Pipelines for RAG](https://doi.org/10.1109/punecon67554.2025.11379254)
- [Personalized Health Insurance Recommendation with Retrieval-Augmented Generation: A Study of Lexical, Dense, and Hybrid Retrieval](https://doi.org/10.1145/3816713.3818802)
- [Page-Aware Retrieval-Augmented Generation for EvalLLM 2026: A Five-Variant Study on French PDFs](http://arxiv.org/abs/2609.34776v1)

نص الإجابة المتحققة، كما خرج من التطبيق:

Lexical retrieval (typically BM25) matches query and document terms. It is often a useful, relatively simple baseline and can be effective when wording overlaps—especially for exact names, identifiers, or technical terms. Its limitation is vocabulary mismatch: a relevant passage may be missed if it expresses the idea with different words.

Dense retrieval embeds queries and passages as vectors and ranks them by semantic similarity. It can retrieve passages that use different wording, but its performance depends on the embedding model and domain; semantic similarity does not guarantee that a passage contains the needed fact. In one reported Natural Questions evaluation, dense retrieval had higher nDCG@10 than BM25 (0.916 versus 0.799), while a separate insurance-RAG study also reported dense retrieval as its strongest of the three approaches [1, 2]. These are task-specific results, not a universal ranking.

Hybrid retrieval combines lexical and dense signals, often by merging candidate lists or using rank fusion such as reciprocal-rank fusion (RRF). Its main rationale is complementarity: the two methods may find different relevant passages. In the Natural Questions evaluation, hybrid RRF increased Recall@100 to 0.997 but gave limited ranking gains over dense retrieval; in the insurance study it outperformed lexical retrieval, though not dense retrieval [1, 2]. A French-PDF preprint found that dense-only and simple lexical–dense fusion underperformed BM25 in its setting, underscoring that hybridization does not automatically help [3].

Practical trade-offs:
• Choose lexical when exact term matching, transparency, or a lightweight baseline matters.
• Choose dense when semantic paraphrase and varied wording are central, and you can validate the embedding model on your corpus.
• Try hybrid when missing either exact-match or paraphrased evidence is costly, or when higher candidate coverage is useful. Tune fusion and retrieval depth against your own queries rather than assuming a fixed win.

Evaluate retrieval separately from generated-answer quality: measure both ranking (e.g., nDCG or MRR) and coverage/recall, then test whether retrieved evidence actually improves answer accuracy and grounding. Results vary by corpus and task, and the cited abstracts provide limited detail for assessing generalizability; the French-PDF result is explicitly a preprint with publication status unverified.

حدود النتيجة: تستند إلى الملخصات المتاحة، ولم تُقرأ الأوراق الكاملة.

### 9.4 استكمال تقييم أعلى خمس أوراق

| الرتبة | المعرف | العنوان | السنة | نوع النشر كما ورد | الصلة | التفسير |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | P6 | [On the Representational Limits of Quantum-Inspired 1024-D Document Embeddings: An Experimental Evaluation Framework](http://arxiv.org/abs/2604.09430v1) | 2026 | preprint; publication status not verified | متوسطة | تركيز ضيق على embeddings مستوحاة من الكم وبيانات اصطناعية؛ يناقش BM25 والدمج لكنه أقل مباشرة من المقارنة الشاملة في الرتبة الثالثة. |
| 2 | P2 | [Personalized Health Insurance Recommendation with Retrieval-Augmented Generation: A Study of Lexical, Dense, and Hybrid Retrieval](https://doi.org/10.1145/3816713.3818802) | 2026 | conference-paper | عالية | يقارن الطرق الثلاث مباشرة في RAG للتأمين؛ دليل مجالي وليس ترتيبًا عامًا ثابتًا. |
| 3 | P1 | [Evaluating Lexical, Dense, and Hybrid Retrieval Pipelines for RAG](https://doi.org/10.1109/punecon67554.2025.11379254) | 2025 | conference-paper | عالية | تقييم مباشر للطرق الثلاث على Natural Questions مع مقاييس الدقة والاسترجاع والكفاءة؛ يطابق السؤال بدقة. |
| 4 | P5 | [Page-Aware Retrieval-Augmented Generation for EvalLLM 2026: A Five-Variant Study on French PDFs](http://arxiv.org/abs/2609.34776v1) | 2026 | preprint; publication status not verified | عالية | مقارنة متغيرات BM25 وdense والدمج وإعادة الترتيب على PDF فرنسي؛ مسودة توضح اعتماد النتائج على السياق. |
| 5 | P7 | [BM25 and Dense Retrieval Are Complementary for Portuguese Clinical Text: An Empirical Study of Hybrid RAG Across 500 Clinical Queries](https://doi.org/10.21203/rs.3.rs-10757954/v1) | 2026 | unknown; peer review not verified | عالية | مقارنة تجريبية بين الطرق الثلاث في نص طبي برتغالي؛ الصلة المنهجية عالية مع حدود المجال والتحكيم غير المتحقق. |

ورقة embeddings الضيقة في الرتبة الأولى ليست أفضل تطابق شامل من الدراسة المقارنة في الثالثة؛ اختارت الإجابة الدراسة الثالثة مرجعًا أول ولم تستخدم الورقة الضيقة. هذا يوضح حدود الترتيب اللفظي وقدرة التركيب على الاختيار من عدة نتائج. وصلت أوراق arXiv وPaper Finder المتأخرة إلى أعلى التوصيات دون تغيير المعرّفات أو إخراج الأدلة السابقة.

بإضافة الإعادة إلى الأسئلة الخمسة المكتملة، أصبح التقييم النوعي **30 موضعًا: 17 عالية الصلة، و11 متوسطة، و2 منخفضة**. لا تُستبدل بيانات المحاولة القديمة المفقودة بأثر الإعادة؛ هما محاولتان منفصلتان. يبقى القرار إبقاء BM25 دون تعديل للنسخة الأولى ذات القيود المعلنة، دون مبرر مثبت لإضافة خدمة reranking مدفوعة.

### 9.5 الاستخدام والمصالحة

| البيان | القيمة |
| --- | --- |
| استدعاءات النموذج | 4 |
| توكنات إدخال | 27705 |
| مخبأة ضمن الإدخال | 15358 |
| توكنات إخراج | 612 |
| التكلفة الإضافية USD | 0.00169428 |
| المهمة القديمة محفوظة USD | 0.00085047 |
| سقف الإعادة USD | 0.03 |

| سجل Supabase | قبل الإعادة | بعد الإعادة |
| --- | --- | --- |
| عدد الاستدعاءات | 469 | 473 |
| اليوم USD | 0.01138328 | 0.01307756 |
| المشروع USD | 0.13653850 | 0.13823278 |
| الحجز التاريخي USD | 0.00274225 | 0.00274225 |

فرق اليوم والمشروع يساوي تكلفة الإعادة تمامًا؛ أربعة استدعاءات جديدة مسوّاة، دون حجوزات جديدة غير محسومة. بقي الحجز التاريخي محسوبًا بلا حذف أو إعادة ضبط. تكلفة الدفعة الأصلية مع هذه الإعادة **$0.00962086**؛ التكلفة الإضافية لهذه المهمة وحدها **$0.00169428**. الحساب من usage وأسعار التطبيق دون ادعاء مراجعة فاتورة المزود.

### 9.6 الانحدار والقرار الحالي

نجحت المجموعة الكاملة بعد الإعادة: **242 اختبارًا، صفر فشل، 37.059 ثانية**. حافظت على الأولوية OpenAlex → arXiv → Paper Finder → Semantic Scholar، وتعطيل Asta، وBM25 والتحقق من الاستشهادات والويب وExa وضوابط Supabase. طابقت بصمات ملفات التنفيذ قبل هذه المهمة وبعدها. لا إصلاحات في كود التطبيق أو الاتصال في هذه المتابعة؛ التعديل الوحيد للمستودع هو تحديث هذا التقرير، مع بقاء تعديلات الترقية السابقة المراجعة والمختبرة جاهزة للرفع.

**القرار الحالي: جاهزة لمراجعة GitHub PR، مع بقاء الدمج والنشر بحاجة إلى موافقة المستخدم.** نجحت إعادة السؤال المتوقف، والمصالحة والانحدار. تُحفظ واقعة الانقطاع السابقة وحدود المراقبة القصيرة، والاعتماد على الملخصات، وجودة ترتيب الأوراق، وفجوات تغطية بعض الادعاءات كقيود معلنة. لم تتغير Cloud Secrets أو إعدادات التطبيق المنشور. لا يعني نجاح المراجعة ضمان توفر الخدمات دائمًا.

التحقق من الأسرار والفرق يسبق commit والرفع. تُرفع ملفات الكود والاختبارات والتقرير غير السري فقط؛ تبقى .env و.runtime والآثار الخام وقواعد البيانات خارج Git. لن تُحذف آثار الفشل الأصلية أو تُجمّل.

أدلة المتابعة المحلية غير المرفوعة:

- .runtime/budget_retest_20261129/budget_checks.json
- .runtime/budget_retest_20261129/budget_rpc_diagnostics.json
- .runtime/budget_retest_20261129/status.json
- .runtime/budget_retest_20261129/audit.json
- .runtime\traces\6aed1fe8d27d4ef18f947701f9b41784.jsonl
