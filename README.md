# ПР №14 — CI/CD және Continuous Testing (Студенттерді тіркеу жүйесі)

Pipeline: Git -> Build -> Test || Static Analysis -> Quality Gate -> Deploy -> Notify
(`.github/workflows/ci.yml`, GitHub Actions).

## Жергілікті іске қосу
    pip install -r requirements-dev.txt
    python -m pytest                      # unit testтер
    python run_pipeline.py --ref run-1 --label run-1-baseline   # бүкіл pipeline
Іске қосулар (git тегтері): run-1 бастапқы, run-2 әдейі қате (Test құлайды), run-3 түзету,
run-4 тесттерсіз код (Quality Gate құлайды, coverage < 85%), run-5 тесттер қосылды.
Нәтижелер: out/<run>/ (логтар, pipeline.json, artifacts/).

## GitHub-қа жіберу
    git remote add origin https://github.com/<аккаунт>/student-registration.git
    git push -u origin main --tags
Содан кейін GitHub -> Actions бетінде workflow автоматты жүреді.
