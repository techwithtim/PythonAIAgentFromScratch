"""Local connected UI. Research executes only inside the explicit submit branch."""

import hashlib
import html
from pathlib import Path
from uuid import uuid4

import streamlit as st

import streamlit_backend as backend
from frontend.app import linked_summary, t, toggle_language, language
from frontend.contracts import MODE_LABELS, ResearchRequest
from frontend.demo import EXAMPLES
from frontend.i18n import translate
import deployment_policy

PAGES = {"workspace": "مساحة البحث", "history": "الأبحاث السابقة", "reports": "التقارير", "about": "عن التطبيق"}


def gateway():
    if "live_gateway" not in st.session_state:
        st.session_state.live_gateway = backend.create_gateway()
    return st.session_state.live_gateway


def initialize():
    for key, value in {"ui_language": "ar", "live_page": "workspace", "live_query": "",
                       "live_mode": "web", "live_active": None, "live_error": None,
                       "live_busy": False, "live_last_signature": None}.items():
        if key not in st.session_state:
            st.session_state[key] = value


def open_history(task_id):
    try:
        if gateway().cloud_mode:
            st.session_state.live_active = gateway().results[task_id][0]
        else:
            st.session_state.live_active = gateway().open_history(task_id)
        st.session_state.live_error = None
        st.session_state.live_page = "workspace"
    except (backend.GatewayError, KeyError):
        st.session_state.live_error = "تعذّر فتح البحث السابق. حاول مرة أخرى."


def navigate(page):
    st.session_state.live_page = page


def example(mode):
    st.session_state.live_query = t(EXAMPLES[mode])
    st.session_state.live_mode = mode
    st.session_state.live_page = "workspace"


def history_items(query="", *, prefix="recent"):
    try:
        if gateway().cloud_mode:
            # Only this session's gateway results; never consult shared storage.
            records = [result for result, _ in gateway().results.values()
                       if query.casefold() in (result.request.query + " " + result.topic).casefold()]
        else:
            records = gateway().history(query, limit=5)
        records = sorted(records, key=lambda record: record.created_at, reverse=True)[:5]
        if not records:
            st.caption(t("لا توجد أبحاث سابقة حتى الآن.") if not query else t("لا توجد أبحاث سابقة مطابقة."))
        for record in records:
            task_id = record.id if gateway().cloud_mode else record.task_id
            question = record.request.query if gateway().cloud_mode else record.question
            st.button(question[:100], key=f"{prefix}_{task_id}", width="stretch",
                      help=question, on_click=open_history, args=(task_id,))
    except backend.GatewayError:
        st.warning(t("تعذّر عرض الأبحاث السابقة. حاول مرة أخرى."))


def report_controls(result):
    st.caption(t("حفظ الخادم اختياري ويتطلب موافقتك؛ تنزيل النص لا يشغّل بحثًا جديدًا."))
    confirmed = st.checkbox(t("أوافق على حفظ هذا التقرير داخل reports على هذا الجهاز"), key="live_consent_" + result.id)
    saved = gateway().saved.get(result.id)
    left, right = st.columns(2)
    with left:
        if st.button(t("حُفظ التقرير") if saved else t("حفظ التقرير"), key="live_save_" + result.id,
                     disabled=not confirmed or bool(saved), width="stretch"):
            try:
                saved = gateway().save_report(result.id, consent=confirmed)
                if saved.get("status") != "saved":
                    st.error(t("تعذّر حفظ التقرير؛ تحقق من التقارير قبل إعادة المحاولة."))
            except backend.GatewayError:
                st.error(t("تعذّر حفظ التقرير؛ تحقق من التقارير قبل إعادة المحاولة."))
    with right:
        st.download_button(t("تنزيل التقرير TXT"), data=result.report.encode("utf-8"),
            file_name=f"research_{result.request.mode}_{result.id}.txt", mime="text/plain; charset=utf-8",
            key="live_download_" + result.id, width="stretch", on_click="ignore")
    if saved and saved.get("status") == "saved":
        st.success(t("حُفظ التقرير بعد موافقتك."))
        st.write(saved["filename"])


def result_view(result):
    label = t("بحث سابق — لم يُشغّل بحث جديد") if result.historical else t("نتيجة بحث متحققة")
    status = t("اكتمل مع قيود") if result.status == "degraded" else t("اكتمل البحث")
    st.markdown(f'<div class="result-top"><div><small>{html.escape(label)}</small>'
                f'<h2>{html.escape(result.topic)}</h2></div><span class="result-state">{status}</span></div>', unsafe_allow_html=True)
    st.caption(f"{result.created_at} · {result.id} · {t(MODE_LABELS[result.request.mode])}")
    st.write(result.request.query)
    if result.historical:
        st.info(t("هذه نتيجة بحث سابقة؛ لم يبدأ بحث جديد ولم تُراجع المراجع مجددًا."))
    if result.status == "degraded":
        st.warning(t("اكتمل البحث مع قيود: راجع نقص المصادر أو تعذّر الخدمات في الملخص."))
    if result.memory_status == "failed":
        st.warning(t("اكتمل البحث، لكن تعذّر حفظه في السجل. يمكنك تنزيل التقرير للاحتفاظ به."))
    if gateway().cloud_mode:
        st.caption(t("هذه النتيجة خاصة بالجلسة؛ نزّل التقرير للاحتفاظ به. لا تُحفظ في سجل أبحاث مشترك."))
    if not result.historical:
        metrics = st.columns(3)
        metrics[0].metric(t("المصادر"), len(result.sources))
        metrics[1].metric(t("استدعاءات النموذج"), result.model_calls)
        metrics[2].metric(t("التكلفة المحسوبة"), f"${result.cost_nanos / 1e9:.8f}")
        st.caption(f"{t('توكنات الإدخال / الإخراج')}: {result.input_tokens} / {result.output_tokens}")
    summary, sources, tools, report = st.tabs([t("الملخص"), t("المصادر"), t("الأدوات والمسار"), t("التقرير")])
    with summary:
        st.markdown(linked_summary(result))
    with sources:
        for index, source in enumerate(result.sources, 1):
            st.markdown(f'<div class="source-card"><span class="source-number">{index:02}</span><div>'
                f'<a href="{html.escape(source.url, quote=True)}" target="_blank" rel="noopener noreferrer">'
                f'{html.escape(source.title)}</a><p>{html.escape(t(source.description))}</p></div></div>', unsafe_allow_html=True)
    with tools:
        st.caption(t("أدوات البحث المسجّلة لهذه النتيجة؛ لا يعاد تشغيلها عند فتح التبويب."))
        st.markdown('<div class="tool-chips">' + "".join(f'<span class="tool-chip">{html.escape(tool)}</span>'
                    for tool in result.tools_used) + '</div>', unsafe_allow_html=True)
        if result.request.mode == "scientific":
            st.caption(t("البحث العلمي يعتمد على الملخصات والبيانات الوصفية فقط، دون قراءة الأوراق الكاملة."))
    with report:
        st.text_area(t("معاينة التقرير"), result.report, disabled=True, height=250, key="live_report_" + result.id)
        report_controls(result)


def workspace():
    st.markdown(t('<div class="hero"><div class="eyebrow">AI RESEARCH ASSISTANT</div><h1>ابدأ بسؤال.<br><span class="accent">رتّب رحلتك إلى المعرفة.</span></h1><p>مساحة واحدة للبحث في الويب ومراجعة الأدبيات العلمية، مع ملخص واضح ومراجع يسهل الرجوع إليها.</p></div>'), unsafe_allow_html=True)
    with st.container(border=True, key="research_input"):
        st.radio(t("نمط البحث"), ("web", "scientific"), key="live_mode", horizontal=True,
                 format_func=lambda value, locale=language(): translate(MODE_LABELS[value], locale))
        if st.session_state.live_mode == "scientific":
            st.caption(t("البحث العلمي يعتمد على الملخصات والبيانات الوصفية فقط، دون قراءة الأوراق الكاملة."))
        st.text_area(t("ما الذي تريد استكشافه؟"), key="live_query", height=110)
        signature = hashlib.sha256((st.session_state.live_mode + "\n" + st.session_state.live_query.strip()).encode()).hexdigest()
        repeated = signature == st.session_state.live_last_signature
        repeat_key = "live_repeat_" + st.session_state.get("live_request_id", "new")
        repeat_consent = st.checkbox(t("أطلب إعادة بحث السؤال نفسه مع احتمال تكلفة جديدة"), key=repeat_key) if repeated else False
        submitted = st.button(t("ابدأ البحث"), key="start_research", type="primary", width="stretch",
                              disabled=st.session_state.live_busy or not gateway().research_enabled
                              or not st.session_state.live_budget_available)
        st.caption(t("اختر النمط واكتب سؤالك. لن يبدأ البحث حتى تضغط زر البدء."))
    if not gateway().research_enabled or not st.session_state.live_budget_available:
        st.warning(t("البحث غير متاح حاليًا. يرجى المحاولة لاحقًا."))
    if submitted:
        if repeated and not repeat_consent:
            st.warning(t("هذه المحاولة موجودة في الجلسة؛ لإعادة البحث وافق صراحةً على التكلفة الجديدة."))
        else:
            st.session_state.live_active = None
            st.session_state.live_error = None
            try:
                request = ResearchRequest(st.session_state.live_query, st.session_state.live_mode)
                st.session_state.live_last_signature = signature
                st.session_state.live_request_id = uuid4().hex
                st.session_state.live_busy = True
                with st.status(t("جارٍ البحث والتحقق…"), expanded=True) as status:
                    progress = st.progress(0, text=t("الانتظار حتى اكتمال التحقق"))
                    try:
                        result = gateway().research(request, lambda step: progress.progress(step.fraction, text=t(step.label)),
                                                    request_id=st.session_state.live_request_id)
                    except backend.GatewayError:
                        status.update(label=t("تعذّر إكمال البحث"), state="error")
                        raise
                    status.update(label=t("اكتمل التحقق من النتيجة"), state="complete", expanded=False)
                st.session_state.live_active = result
            except ValueError as error:
                st.session_state.live_error = str(error)
            except backend.GatewayError:
                st.session_state.live_error = "تعذّر إكمال البحث. حاول لاحقًا أو عدّل سؤالك."
            finally:
                st.session_state.live_busy = False
            # Refresh history and spending after the attempt, without resubmission.
            st.rerun()
    if st.session_state.live_error:
        st.error(t(st.session_state.live_error))
    if st.session_state.live_active is not None:
        with st.container(border=True):
            result_view(st.session_state.live_active)


def render():
    st.set_page_config(page_title="AI Research Assistant", page_icon="◈", layout="wide")
    initialize()
    deployment_policy.initialize_secrets(st.secrets)
    st.markdown("<style>" + Path(__file__).with_name("style.css").read_text(encoding="utf-8") + "</style>", unsafe_allow_html=True)
    if language() == "en":
        st.markdown('<style>[data-testid="stMain"],[data-testid="stSidebar"]{direction:ltr;} '
                    '[data-testid="stMarkdownContainer"],h1,h2,h3{text-align:left!important;}</style>', unsafe_allow_html=True)
    st.button("English" if language() == "ar" else "العربية", key="ui_language_toggle", on_click=toggle_language)
    try:
        gateway()
    except backend.GatewayError:
        st.error(t("البحث غير متاح حاليًا. يرجى المحاولة لاحقًا."))
        return
    if gateway().cloud_mode and deployment_policy.cloud_probe_enabled():
        try:
            deployment_policy.free_exa_probe()
        except Exception:
            pass  # Optional diagnostic only; research has its own provider recovery.
    try:
        gateway().budget_status()
        st.session_state.live_budget_available = True
    except backend.GatewayError:
        st.session_state.live_budget_available = False
    with st.sidebar:
        st.markdown(t('<div class="brand"><div class="brand-mark">◈</div><div><strong>المساعد البحثي</strong><small>RESEARCH STUDIO</small></div></div>'), unsafe_allow_html=True)
        st.caption(t("التنقل"))
        with st.container(key="live_navigation"):
            icons = {"workspace": ":material/search:", "history": ":material/history:",
                     "reports": ":material/description:", "about": ":material/info:"}
            for page, label in PAGES.items():
                st.button(t(label), key="live_nav_" + page, icon=icons[page], width="stretch",
                          type="primary" if st.session_state.live_page == page else "secondary",
                          on_click=navigate, args=(page,))
        st.divider()
        st.markdown(f'<h3 class="sidebar-heading">{t("جرّب المساعد البحثي")}</h3>', unsafe_allow_html=True)
        st.caption(t("اختر أحد الأسئلة المقترحة لتجربة إمكانات المساعد."))
        st.caption(t("البحث في الويب"))
        st.button(t("MCP وربط الأدوات"), on_click=example, args=("web",), key="live_example_web", width="stretch")
        st.caption(t("البحث العلمي"))
        st.button(t("RAG في التعليم"), on_click=example, args=("scientific",), key="live_example_science", width="stretch")
        st.divider()
        st.markdown(f'<h3 class="sidebar-heading">{t("أحدث الأبحاث المحلية")}</h3>', unsafe_allow_html=True)
        history_items()
    page = st.session_state.live_page
    if page == "workspace":
        workspace()
    elif page == "history":
        st.header(t("الأبحاث السابقة"))
        st.caption(t("استعرض أبحاثك السابقة دون بدء بحث جديد."))
        query = st.text_input(t("ابحث بعنوان البحث أو السؤال"), key="live_history_search")
        history_items(query, prefix="search")
    elif page == "reports":
        st.header(t("التقارير"))
        for result_id, saved in gateway().saved.items():
            st.write(saved["filename"])
        if st.session_state.live_active is not None:
            result_view(st.session_state.live_active)
        else:
            st.info(t("افتح بحثًا سابقًا أو أكمل بحثًا جديدًا لمعاينة تقريره وتنزيله."))
    else:
        st.header(t("عن التطبيق"))
        st.write(t("ابحث في الويب أو راجع الأدبيات العلمية، واحصل على ملخص موثق بالمراجع. يمكنك استعراض النتائج وتنزيل التقارير دون بدء بحث جديد."))
        st.write(t("لا يبدأ البحث إلا بطلبك، ويتطلب حفظ التقرير موافقتك. في النسخة السحابية، يبقى سجل أبحاثك ضمن جلستك الحالية."))
