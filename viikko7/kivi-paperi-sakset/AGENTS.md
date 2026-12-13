# Agent notes

- Use Python 3.14 (`.python-version`; `pyproject.toml` requires `>=3.14`). The project has no declared dependencies.
- Run the game from the repository root with `python src/index.py`. It is a console app; game choices are `a` (player vs. player), `b` (basic AI), and `c` (memory AI).
- Application entrypoint is `src/index.py`; `src/pelitehdas.py` maps menu choices to game implementations. Shared round flow and move validation are in `src/kivi_paperi_sakset.py`, while scoring is in `src/tuomari.py`.
- AI implementations are injected into `src/kps_yksinpeli.py`; the improved AI is initialized with a memory size of 10 in `src/kps_parempi_tekoaly.py`.
- There is no test, lint, or build configuration or test suite in this repository. Keep imports consistent with the existing flat `src/` layout when running the app directly.
- Project is a uv project.
- Pre-existing code should be utilized as much as possible and the logic of the code should not be rewritten.
