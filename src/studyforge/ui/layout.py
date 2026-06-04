from __future__ import annotations

import json

import streamlit as st

from studyforge.ai.ollama_client import OllamaError
from studyforge.ai.study_service import StudyService
from studyforge.config import settings
from studyforge.documents.extractors import SUPPORTED_EXTENSIONS, UnsupportedDocumentError
from studyforge.ui.components import save_uploaded_file


def run_app() -> None:
    st.set_page_config(page_title="StudyForge AI", page_icon="SF", layout="wide", initial_sidebar_state="expanded")
    _inject_styles()

    settings.ensure_runtime_dirs()
    service = _get_service()

    st.title("StudyForge AI")
    st.caption("Локальный AI-инструмент для подготовки к учебе по загруженным материалам.")

    with st.sidebar:
        st.header("Документ")
        uploaded_file = st.file_uploader("Загрузите PDF, DOCX или TXT", type=["pdf", "docx", "txt"])
        if uploaded_file:
            if st.button("Проанализировать файл", type="primary", use_container_width=True):
                _ingest_uploaded_file(service, uploaded_file)

        st.divider()
        documents = service.list_documents()
        if documents:
            labels = {
                document.id: f"{document.original_filename} ({document.text_length:,} символов)"
                for document in documents
            }
            selected = st.selectbox("История загрузок", options=[document.id for document in documents], format_func=labels.get)
            st.session_state["active_document_id"] = selected
        else:
            st.info("Пока нет загруженных документов.")

        st.divider()
        st.caption(f"Chat: {settings.chat_model}")
        st.caption(f"Embeddings: {settings.embed_model}")

    active_document_id = st.session_state.get("active_document_id")
    if not active_document_id:
        _empty_state()
        return

    document = service.documents.get_document(active_document_id)
    if not document:
        st.warning("Выбранный документ не найден.")
        return

    st.subheader(document.original_filename)
    st.caption(f"Тип: {document.file_type.upper()} · Размер текста: {document.text_length:,} символов")

    tabs = st.tabs(["Конспект", "Тест", "Термины", "Карточки", "Чат"])
    with tabs[0]:
        _generation_panel(
            "Сделать конспект",
            "summary",
            lambda: service.generate_summary(document.id),
        )
    with tabs[1]:
        count = st.slider("Количество вопросов", min_value=4, max_value=15, value=8)
        _generation_panel(
            "Создать тест",
            "questions",
            lambda: service.generate_questions(document.id, count=count),
        )
    with tabs[2]:
        _generation_panel(
            "Выделить термины",
            "terms",
            lambda: service.generate_terms(document.id),
        )
    with tabs[3]:
        _generation_panel(
            "Сгенерировать карточки",
            "flashcards",
            lambda: service.generate_flashcards(document.id),
        )
    with tabs[4]:
        _chat_panel(service, document.id)


@st.cache_resource
def _get_service() -> StudyService:
    return StudyService()


def _ingest_uploaded_file(service: StudyService, uploaded_file) -> None:
    suffix = "." + uploaded_file.name.rsplit(".", 1)[-1].lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        st.error("Поддерживаются только PDF, DOCX и TXT.")
        return

    try:
        temp_path = save_uploaded_file(uploaded_file, suffix=suffix)
        with st.spinner("Извлекаю текст и индексирую документ..."):
            document = service.ingest_file(temp_path, original_filename=uploaded_file.name)
        st.session_state["active_document_id"] = document.id
        st.success("Документ загружен и готов к работе.")
        st.rerun()
    except (UnsupportedDocumentError, ValueError, RuntimeError, OllamaError) as exc:
        st.error(str(exc))


def _generation_panel(button_label: str, artifact_type: str, generate):
    latest = None
    active_document_id = st.session_state.get("active_document_id")
    service = _get_service()
    if active_document_id:
        latest = service.artifacts.get_latest_artifact(active_document_id, artifact_type)

    if st.button(button_label, type="primary", use_container_width=False):
        try:
            with st.spinner("Генерирую результат через локальную модель..."):
                result = generate()
            st.markdown(result)
        except (RuntimeError, ValueError, OllamaError) as exc:
            st.error(str(exc))
        return

    if latest:
        try:
            content = json.loads(latest.content_json)
            st.markdown(content.get("text", latest.content_json))
        except json.JSONDecodeError:
            st.markdown(latest.content_json)
    else:
        st.info("Нажмите кнопку, чтобы создать материал по выбранному документу.")


def _chat_panel(service: StudyService, document_id: int) -> None:
    history = service.chat_messages.list_messages(document_id)
    for message in history:
        with st.chat_message("user"):
            st.write(message.question)
        with st.chat_message("assistant"):
            st.write(message.answer)

    question = st.chat_input("Задайте вопрос по документу")
    if question:
        with st.chat_message("user"):
            st.write(question)
        try:
            with st.spinner("Ищу ответ в документе..."):
                answer = service.answer_question(document_id, question)
            with st.chat_message("assistant"):
                st.write(answer)
        except (RuntimeError, ValueError, OllamaError) as exc:
            st.error(str(exc))


def _empty_state() -> None:
    left, right = st.columns([1.1, 0.9])
    with left:
        st.subheader("Загрузите учебный материал")
        st.write(
            "StudyForge AI превратит лекцию, конспект или практическое задание "
            "в конспект, вопросы, термины, карточки и чат по документу."
        )
    with right:
        st.info("Перед первым запуском установите Ollama и скачайте модели qwen2.5:7b и bge-m3.")


def _inject_styles() -> None:
    st.markdown(
        """
        <style>
        .stApp {
            background: #f7f8fb;
            color: #111827;
        }
        .stApp h1, .stApp h2, .stApp h3, .stApp p, .stApp label, .stApp span {
            color: #111827;
        }
        div[data-testid="stSidebar"] {
            background: #ffffff;
            border-right: 1px solid #e5e7eb;
        }
        .stButton > button {
            border-radius: 8px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
