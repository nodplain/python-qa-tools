# Python QA Tools

Три инструмента для автоматизированного тестирования и мониторинга качества ПО.

## Инструменты

| # | Проект | Описание | Технологии |
|---|--------|----------|------------|
| 1 | API Tester | 15+ автотестов REST API с CI | pytest, requests |
| 2 | Log Validator | Парсинг логов и детекция аномалий | Python stdlib |
| 3 | Service Monitor | Мониторинг TCP-сервисов + HTML-отчёт | socket, jinja2 |

## Быстрый старт

```bash
pip3 install -r requirements.txt
python3 -m pytest . -v
```

## Результаты

- API Tester: покрывает 6 эндпоинтов, 3 HTTP-метода, граничные значения
- Log Validator: детектирует 3 типа аномалий, обрабатывает 500+ строк/сек
- Service Monitor: проверяет N хостов параллельно, генерирует отчёт за <1 сек

---

# Python QA Tools (English)

Three automated QA tools for testing and monitoring software quality.

## Tools

| # | Project | Description | Technologies |
|---|---------|-------------|--------------|
| 1 | API Tester | 15+ REST API autotests with CI | pytest, requests |
| 2 | Log Validator | Log parsing and anomaly detection | Python stdlib |
| 3 | Service Monitor | TCP service monitoring + HTML report | socket, jinja2 |

## Quick Start

```bash
pip3 install -r requirements.txt
python3 -m pytest . -v
```

## Results

- API Tester: covers 6 endpoints, 3 HTTP methods, and edge values
- Log Validator: detects 3 anomaly types, processes 500+ lines/sec
- Service Monitor: checks N hosts in parallel and generates report in <1 sec
