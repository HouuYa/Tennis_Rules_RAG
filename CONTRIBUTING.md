Developer quickstart

1) Create virtualenv and install test deps

```bash
py -3 -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements-dev.txt
```

2) Run tests

```bash
pytest
```

3) Format (optional)

```bash
pip install black
python -m black .
```

4) Add new feature on a feature branch and open PR

- Branch name: `feature/xxxx`
- Run tests and ensure coverage is >= 80%
- Add tests for new functionality

Thank you for contributing!
