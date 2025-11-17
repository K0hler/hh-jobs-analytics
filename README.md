# HH Jobs Analytics

[![Build Status](https://github.com/username/hh-jobs-analytics/workflows/CI/badge.svg)](https://github.com/username/hh-jobs-analytics/actions?query=workflow%3ACI)
[![Tests](https://github.com/username/hh-jobs-analytics/workflows/CI/badge.svg)](https://github.com/username/hh-jobs-analytics/actions?query=workflow%3ATests)
[![Python Version](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/release/python-390/)
[![License](https://img.shields.io/github/license/username/hh-jobs-analytics.svg)](LICENSE)

## Описание проекта

HH Jobs Analytics - это проект обработки данных, предназначенный для HR-аналитики, в частности для анализа вакансий и зарплат с hh.ru. Проект направлен на:

- Парсинг вакансий с hh.ru по ключевым словам (Python, Data Engineer, MLOps)
- Сохранение собранных данных в базу данных
- Проведение анализа, включая распределение зарплат, анализ топ-навыков и другие инсайты
- Визуализацию результатов через интерактивную панель

Этот проект демонстрирует практические навыки в области инженерии данных, включая веб-скрэпинг, ETL-процессы, очистку данных и аналитическую подачу результатов через дашборд.

## Быстрый старт

### Вариант 1: Установка с помощью Conda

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

3. Установите зависимости:
   ```bash
   pip install -r requirements.txt
   ```

4. Запустите сбор данных (опционально):
   ```bash
   python -m src.scraper.main --search "Python" --area "Moscow" --max_pages 1
   ```

5. Запустите ETL процесс:
   ```bash
   python -m src.etl.pipeline
   ```

6. Запустите дашборд:
   ```bash
   streamlit run src/dashboard/app.py
   ```

### Вариант 2: Запуск с Docker

1. Соберите и запустите сервисы:
   ```bash
   docker-compose -f docker/docker-compose.yml up -d
   ```

2. Приложение будет доступно по адресу: http://localhost:8501

3. Запустите сбор данных (опционально):
   ```bash
   docker-compose -f docker/docker-compose.yml run scraper-worker python src/scraper/hh_scraper.py --search "Python" --area "Moscow" --max_pages 1
   ```

## Технологический стек

- **Python** - Основной язык программирования
- **Веб-скрэпинг** - Requests, BeautifulSoup или Selenium для сбора данных
- **База данных** - PostgreSQL для хранения данных
- **Обработка данных** - Pandas, NumPy для трансформации данных
- **Визуализация** - Streamlit для интерактивной панели
- **Управление окружением** - Conda/Anaconda
- **Контроль версий** - Git
- **Контейнеризация** - Docker (опционально)

## Архитектура приложения

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              HH Jobs Analytics System                           │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                 │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────────┐  │
│  │   HH.ru     │───▶│   Scraper   │───▶│    ETL      │───▶│   PostgreSQL  │  │
│  │   API       │    │   Worker    │    │  Pipeline   │    │   Database    │  │
│  └─────────────┘    └─────────────┘    └─────────────┘    └─────────────────┘  │
│         │                   │                   │                   │           │
│         │                   └───────────────────┼───────────────────┘           │
│         │                                       │                   │           │
│         └───────────────────────────────────────┼───────────────────┘           │
│                                                 │                               │
│  ┌──────────────────────────────────────────────▼─────────────────────────────┐ │
│  │                              Data Processing                               │ │
│  │  ┌─────────────┐    ┌──────────────────┐    ┌──────────────────────────┐   │ │
│  │  │Raw Data     │    │Transform &       │    │Analytics &               │   │ │
│  │  │Storage      │───▶│Normalization     │───▶│Visualization             │   │ │
│  │  │(NDJSON)     │    │(Pandas/Python)  │    │(Streamlit Dashboard)     │   │ │
│  │  └─────────────┘    └──────────────────┘    └──────────────────────────┘   │ │
│  └─────────────────────────────────────────────────────────────────────────────┘ │
│                                                                                 │
│  ┌─────────────────────────────────────────────────────────────────────────────┐ │
│  │                         Deployment Options                                │ │
│  │  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────────────┐ │ │
│  │  │  Local Setup    │    │   Docker        │    │  Cloud Deployment     │ │ │
│  │  │  (Conda)        │    │  (Compose)      │    │  (Kubernetes/AWS)     │ │ │
│  │  └─────────────────┘    └─────────────────┘    └─────────────────────────┘ │ │
│  └─────────────────────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────────────┘
```

### Компоненты системы:

1. **HH.ru API**: Источник данных для вакансий
2. **Scraper Worker**: Собирает данные из API с заданными параметрами
3. **ETL Pipeline**: Обрабатывает, трансформирует и загружает данные
4. **PostgreSQL**: Хранит обработанные данные в структурированном виде
5. **Data Processing**: Логика обработки и нормализации данных
6. **Streamlit Dashboard**: Визуализация данных и аналитика
7. **Deployment Options**: Поддержка локальной, Docker и облачной установки

## Установка и запуск

### Предварительные требования
- Установленный Anaconda или Miniconda
- Docker (опционально, для PostgreSQL)

## Примеры команд для сбора и загрузки данных

### Сбор данных

Скрипт скрапинга позволяет собирать данные с HH.ru с различными параметрами:

```bash
# Базовый запуск
python -m src.scraper.hh_scraper --search "Python" --area "Moscow" --max_pages 5

# Поиск по нескольким ключевым словам
python -m src.scraper.hh_scraper --search "Data Engineer" --area "Saint Petersburg" --max_pages 3

# Поиск без указания региона (все регионы)
python -m src.scraper.hh_scraper --search "Machine Learning" --max_pages 2

# Запуск с кастомной директорией для сохранения
python -m src.scraper.hh_scraper --search "Backend" --area "Novosibirsk" --output_dir "data/raw" --max_pages 1
```

### Загрузка и преобразование данных

После сбора данных, выполните ETL процесс:

```bash
# Запуск полного ETL процесса
python -m src.etl.transform

# Загрузка в базу данных
python -m src.etl.load_to_db

# Использование Docker для ETL
docker-compose -f docker/docker-compose.yml run scraper-worker python -m src.etl.load_to_db
```

### Использование данных для дашборда

Дашборд автоматически использует данные из `data/processed/vacancies.parquet`. Убедитесь, что ETL процесс был запущен перед запуском дашборда.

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

## Взаимодействие с приложением

### Streamlit Dashboard

Приложение Streamlit запускается на http://localhost:8501 и предоставляет интерактивный интерфейс для анализа данных. 

Для программного взаимодействия с дашбордом используйте возможности Streamlit для кэширования и параметров URL:

```
# Пример URL с параметрами фильтрации
http://localhost:8501/?region=Moscow&keyword=Python&date_from=2023-01-01&date_to=2023-12-31
```

Приложение автоматически обновляет визуализации на основе фильтров.

## Запуск с использованием Docker

Проект также может быть запущен с использованием Docker и docker-compose.

Для подробной информации о Docker конфигурации см. [docker/README.md](docker/README.md).

### Требования
- Установленный Docker
- Установленный Docker Compose

### Запуск приложения

1. Для запуска всех сервисов (кроме scraper-worker, который запускается вручную):
   ```bash
   docker-compose -f docker/docker-compose.yml up -d
   ```

2. Приложение Streamlit будет доступно по адресу: `http://localhost:8501`

3. Для запуска скрапера вручную (например, для сбора данных):
   ```bash
   docker-compose -f docker/docker-compose.yml run scraper-worker python src/scraper/hh_scraper.py --search "Python" --area "Moscow" --max_pages 5
   ```

4. Для остановки всех сервисов:
   ```bash
   docker-compose -f docker/docker-compose.yml down
   ```

### Использование сэмпл-данных

Проект включает сэмпл-данные в файле `data/sample/sample_hh.ndjson` для быстрого старта. 
При использовании Docker, данные из этого файла можно обработать с помощью ETL процесса:

```bash
docker-compose -f docker/docker-compose.yml run scraper-worker python -m src.etl.load_to_db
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

Для быстрого старта проект также включает сэмпл-данные в формате NDJSON:
```
data/sample/
└── sample_hh.ndjson
```

Каждый NDJSON-файл содержит вакансии в формате HH.ru API (по одной вакансии на строку):
```json
{"id": "30001", "name": "Junior Python Developer", "employer": {"name": "Tech Corp"}, "area": {"name": "Moscow"}, "salary": {"from": 100000, "to": 150000, "currency": "RUR"}, "published_at": "2023-01-15T10:00:00+03:00", "alternate_url": "https://hh.ru/vacancy/30001", "key_skills": [{"name": "Python"}, {"name": "Django"}], "snippet": {"requirement": "Experience with Python and Django", "responsibility": "Develop web applications"}}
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