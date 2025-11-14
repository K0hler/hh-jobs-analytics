# HH Jobs Analytics

## Описание проекта

HH Jobs Analytics - это проект обработки данных, предназначенный для HR-аналитики, в частности для анализа вакансий и зарплат с hh.ru. Проект направлен на:

- Парсинг вакансий с hh.ru по ключевым словам (Python, Data Engineer, MLOps)
- Сохранение собранных данных в базу данных
- Проведение анализа, включая распределение зарплат, анализ топ-навыков и другие инсайты
- Визуализацию результатов через интерактивную панель

Этот проект демонстрирует практические навыки в области инженерии данных, включая веб-скрэпинг, ETL-процессы, очистку данных и аналитическую подачу результатов через дашборд.

## Технологический стек

- **Python** - Основной язык программирования
- **Веб-скрэпинг** - Requests, BeautifulSoup или Selenium для сбора данных
- **База данных** - PostgreSQL для хранения данных
- **Обработка данных** - Pandas, NumPy для трансформации данных
- **Визуализация** - Streamlit для интерактивной панели
- **Управление окружением** - Conda/Anaconda
- **Контроль версий** - Git
- **Контейнеризация** - Docker (опционально)

## Схема ETL

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Сбор данных   │───▶│ Преобразование & │───▶│   Загрузка в    │───▶│   Панель        │
│   с hh.ru       │    │   Очистка данных │    │   Базу данных   │    │   & Анализ      │
└─────────────────┘    └──────────────────┘    └─────────────────┘    └─────────────────┘
       │                       │                        │                        │
       └───────────────────────┼────────────────────────┼────────────────────────┘
                               │                        │
                           Сырые данные           Обработанные данные
```

Процесс следует типичному шаблону ETL:
1. **Сбор**: Извлечение данных о вакансиях из API hh.ru или веб-страниц
2. **Преобразование**: Очистка, нормализация и обработка данных
3. **Загрузка**: Сохранение обработанных данных в базу данных PostgreSQL
4. **Панель**: Представление инсайтов через интерактивное приложение Streamlit

## Установка и запуск

### Предварительные требования
- Установленный Anaconda или Miniconda
- Docker (опционально, для PostgreSQL)

## HH.ru Scraper

A Python script to scrape job listings from HH.ru with the following features:
- Accepts search parameters (search text, area, pagination settings)
- Uses proper headers to mimic a browser
- Handles pagination with delays between requests
- Parses JSON response from HH API
- Saves results in NDJSON format
- Includes retry logic for network errors
- Logs progress and errors

### Usage

To run the scraper:

```bash
python src/scraper/hh_scraper.py --search "Data Engineer" --area "Moscow" --max_pages 5
```

For more options:

```bash
python src/scraper/hh_scraper.py --help
```

### Предварительные требования
- Установленный Anaconda или Miniconda
- Docker (опционально, для PostgreSQL)

### Настройка окружения

1. Клонируйте репозиторий:
   ```bash
   git clone <repository-url>
   cd hh-jobs-analytics
   ```

2. Создайте conda-окружение:
   ```bash
   conda env create -f environment.yml
   conda activate hh-jobs-analytics
   ```

3. Установите дополнительные зависимости (если есть):
   ```bash
   pip install -r requirements.txt
   ```

4. Настройте базу данных:
   ```bash
   # Вариант 1: Используя Docker
   docker-compose -f docker/postgres/docker-compose.yml up -d

   # Вариант 2: Локальная установка PostgreSQL
   # Убедитесь, что PostgreSQL запущен и доступен
   ```

5. Инициализируйте схему базы данных:
   ```bash
   python -m src.db.initialize
   ```

### Запуск проекта

1. Для запуска конвейера сбора данных:
   ```bash
   python -m src.scraper.main
   ```

2. Для преобразования и загрузки данных:
   ```bash
   python -m src.etl.pipeline
   ```

3. Для запуска панели:
   ```bash
   streamlit run src/dashboard/app.py
   ```

4. Для запуска всех компонентов одновременно:
   ```bash
   # Запуск сбора данных
   python -m src.scraper.main

   # Запуск ETL
   python -m src.etl.pipeline

   # Запуск панели
   streamlit run src/dashboard/app.py
   ```

## Примеры файлов данных

Сырые данные хранятся в `data/raw/` со следующей структурой:

```
data/raw/
├── job_listings_2024-10-25.json
├── job_listings_2024-10-26.json
└── job_listings_2024-10-27.json
```

Каждый JSON-файл содержит список вакансий со следующей схемой:
```json
[
  {
    "id": "3322415",
    "title": "Data Engineer",
    "company": "Tech Company",
    "salary_from": 150000,
    "salary_to": 250000,
    "salary_currency": "RUR",
    "location": "Москва",
    "description": "Looking for experienced Data Engineer...",
    "key_skills": ["Python", "SQL", "Airflow"],
    "published_date": "2024-10-25T10:30:00+0300",
    "url": "https://hh.ru/vacancy/3322415"
  }
]
```

## Как внести вклад

Мы приветствуем вклад в развитие проекта HH Jobs Analytics! Вот как вы можете помочь:

### Начало работы
1. Форкните репозиторий
2. Создайте новую ветку для вашей функции: `git checkout -b feature/new-feature`
3. Внесите изменения
4. Добавьте тесты, если применимо
5. Зафиксируйте изменения: `git commit -m 'Add new feature'`
6. Отправьте в ветку: `git push origin feature/new-feature`
7. Отправьте pull request

### Руководство по вкладу
- Следуйте руководству PEP 8 для Python кода
- Пишите четкие, лаконичные сообщения коммитов
- Документируйте любые новые функции или классы
- Добавляйте тесты для новых функций
- Убедитесь, что все тесты проходят перед отправкой

### Области для вклада
- Улучшение надежности и эффективности веб-скрэпинга
- Добавление дополнительных опций визуализации в панели
- Улучшение процессов очистки и трансформации данных
- Реализация дополнительных аналитических функций
- Оптимизация запросов к базе данных и схемы

## TODO

- [ ] Реализовать надежную обработку ошибок в модуле сбора данных
- [ ] Добавить поддержку дополнительных параметров поиска (локация, уровень опыта)
- [ ] Создать автоматическое планирование для сбора данных
- [ ] Реализовать проверки валидации данных в процессе ETL
- [ ] Добавить модульные тесты для всех модулей
- [ ] Улучшить панель дополнительными вариантами визуализации
- [ ] Добавить функционал экспорта в панель
- [ ] Реализовать кэширование для производительности панели
- [ ] Добавить функции мониторинга качества данных
- [ ] Создать документацию для каждого модуля
- [ ] Добавить поддержку дополнительных платформ поиска работы (не только hh.ru)

## Лицензия

Этот проект лицензирован под лицензией MIT - см. файл [LICENSE](LICENSE) для получения подробной информации.

## Database Setup

The project uses SQLAlchemy models to store job vacancies data with the following schema:

- `Vacancy`: Contains job vacancy information (id, title, employer, area, salary_from, salary_to, currency, published_at, description, url, scraped_at)
- `Skill`: Contains skill information (id, name) 
- `VacancySkill`: Junction table for many-to-many relationship between vacancies and skills

### Environment Configuration

Create a `.env` file with your database configuration:

```bash
# PostgreSQL Configuration (optional - SQLite is used by default)
POSTGRES_HOST=localhost
POSTGRES_DB=hh_jobs
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_PORT=5432

# For SQLite (local development) - optional
SQLITE_DB_PATH=jobs.db
```

### Creating Database Tables

You can initialize the database tables using one of these methods:

1. Using the init script:
   ```bash
   python -m src.db.init_db
   ```

2. Using Alembic migrations:
   ```bash
   # Generate a new migration (first time setup)
   alembic revision --autogenerate -m "Initial migration"
   
   # Apply migrations
   alembic upgrade head
   ```

### Loading Data

To load job data from ndjson files in `data/raw/` to the database:

```bash
python -m src.etl.load_to_db
```

This script will:
- Read all .ndjson files from the data/raw directory
- Deduplicate records by vacancy ID
- Parse salary fields to numeric format
- Load data into PostgreSQL or SQLite (based on configuration)