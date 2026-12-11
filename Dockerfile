FROM ghcr.io/astral-sh/uv:python3.12-trixie-slim
LABEL authors="iadzhak"

WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN uv sync --no-dev --frozen --no-install-project

COPY . .

CMD ["uv", "run", "--no-sync", "uvicorn", "src.app:app", "--host", "0.0.0.0", "--port", "8000"]
