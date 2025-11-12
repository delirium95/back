FROM python:3.13

WORKDIR /app

COPY pyproject.toml poetry.lock* /app/
COPY . /app
COPY .env /app/.env

RUN curl -sSL https://install.python-poetry.org | python3 -

ENV PATH="/root/.local/share/pypoetry/venv/bin:$PATH"

RUN poetry install --no-root

CMD ["poetry", "run", "python", "-m", "app.main"]
