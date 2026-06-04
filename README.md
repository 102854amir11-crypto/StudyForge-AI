# StudyForge AI

StudyForge AI — локальное веб-приложение для студентов. Оно превращает учебные PDF, DOCX и TXT-файлы в понятные материалы для подготовки: краткий конспект, вопросы для самопроверки, ключевые термины, flashcards и чат по загруженному документу.

Проект рассчитан на запуск без облачных AI-ключей: генерация работает через локальную LLM в Ollama.

## Возможности MVP

- загрузка учебных материалов PDF, DOCX и TXT;
- извлечение и очистка текста из документов;
- разбиение текста на смысловые фрагменты;
- локальная индексация фрагментов в ChromaDB;
- хранение документов, чанков, результатов генерации и истории чата в SQLite;
- генерация краткого конспекта;
- генерация вопросов для самопроверки;
- выделение ключевых терминов;
- создание карточек “термин — определение”;
- чат, который отвечает только по загруженному документу.

## Стек

- Python
- Streamlit
- SQLite
- Ollama
- ChromaDB
- PyMuPDF
- python-docx
- pytest

## Структура проекта

```text
StudyForge AI/
  app.py
  requirements.txt
  README.md
  examples/
    sample_lecture.txt
  src/
    studyforge/
      ai/
      documents/
      storage/
      ui/
  data/
    uploads/
    chroma/
  assets/
    screenshots/
    demo/
  tests/
```

## Установка

1. Установите Python 3.11 или новее.

2. Создайте виртуальное окружение:

```bash
python -m venv .venv
```

3. Активируйте окружение.

Windows:

```bash
.venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

4. Установите зависимости:

```bash
pip install -r requirements.txt
```

5. Установите Ollama: [ollama.com](https://ollama.com)

6. Скачайте модели:

```bash
ollama pull qwen2.5:7b
ollama pull bge-m3
```

7. Запустите приложение:

```bash
streamlit run app.py
```

После запуска откройте адрес, который покажет Streamlit, обычно `http://localhost:8501`.

## Настройки

Можно изменить модели и пути через переменные окружения. Пример находится в `.env.example`.

```bash
STUDYFORGE_OLLAMA_BASE_URL=http://localhost:11434
STUDYFORGE_CHAT_MODEL=qwen2.5:7b
STUDYFORGE_EMBED_MODEL=bge-m3
STUDYFORGE_DATABASE_PATH=data/studyforge.sqlite
STUDYFORGE_CHROMA_PATH=data/chroma
```

## Скриншоты

Скриншоты интерфейса хранятся в `assets/screenshots/`.

![Главный экран StudyForge AI](assets/screenshots/studyforge-home.png)

## GIF-демонстрация

Короткая демонстрация работы проекта хранится в `assets/demo/`.

![Короткая демонстрация StudyForge AI](assets/demo/studyforge-demo.gif)

## Как это работает

1. Пользователь загружает файл.
2. StudyForge извлекает текст из PDF, DOCX или TXT.
3. Текст сохраняется в SQLite и режется на фрагменты.
4. Фрагменты индексируются в ChromaDB с embedding-моделью Ollama.
5. Конспект, тест, термины и карточки генерируются локальной chat-моделью.
6. Чат сначала ищет релевантные фрагменты документа, затем отвечает только по найденному контексту.

Если в документе нет ответа на вопрос, приложение должно отвечать: “В загруженном документе нет достаточно информации для ответа.”

## Тесты

```bash
pytest
```

## Roadmap

- поддержка нескольких документов в одной учебной сессии;
- улучшенная история загрузок;
- экспорт конспекта в PDF;
- режим подготовки к экзамену;
- статистика повторения карточек;
- темная тема;
- FastAPI backend для будущей React-версии;
- реальные скриншоты и короткая GIF-демонстрация.

## Пример документа

Для первого запуска можно использовать `examples/sample_lecture.txt`.
