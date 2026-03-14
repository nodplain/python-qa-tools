## Log Validator
Парсинг и валидация логов приложений, детекция аномалий.
- Форматы: любые текстовые логи с timestamp
- Детектирует: серии ошибок, временные разрывы, дубли
- Запуск: python validator.py sample_logs/sample.log
- Тесты: pytest 02_log_validator/ -v
