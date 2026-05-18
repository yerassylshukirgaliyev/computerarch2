# SSD / FTL Simulator

Это часть проекта для **участника 1**.

Моя часть: backend и базовая логика SSD / FTL симулятора.

## Что лежит в этой части

- `backend/main.py` - FastAPI backend и учебная логика симуляции.
- `backend/requirements.txt` - зависимости Python.
- `run-local.bat` и `run-local.ps1` - запуск backend без Docker.
- `PARTICIPANT_1_TASK.md` - что именно делает участник 1.
- `AI_USAGE.md` - журнал использования ИИ.

Frontend, теория, тесты и финальная документация будут добавлены другими участниками отдельными коммитами.

## Как запустить мою часть без Docker

```powershell
.\run-local.bat
```

После запуска открой:

- API: <http://localhost:8000>
- API docs: <http://localhost:8000/docs>

Через `/docs` можно вручную проверить запросы:

- `GET /api/health`
- `POST /api/simulate`

## Коммит участника 1

```bash
git add .
git commit -m "Add backend simulator base"
git push
```
