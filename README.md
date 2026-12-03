# ПР №14 — CI/CD және Continuous Testing («Золотое Яблоко»)
Pipeline: Git push -> Build -> Test (+Coverage) -> Static Analysis -> Quality Gate -> Deploy (имитация) -> Notification
Файл: .github/workflows/ci.yml

Жергілікті тексеру:  python -m pip install -r requirements.txt ; python -m pytest --cov=app
