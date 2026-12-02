FROM python:3.12-slim
# uv installs exactly what uv.lock pins (and CI tests), not whatever is newest on deploy day
COPY --from=ghcr.io/astral-sh/uv:0.12.13 /uv /bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
COPY src ./src
# No dev or build groups: just the bot and its runtime dependencies, installed into /app/.venv
RUN uv sync --locked --no-default-groups --no-editable --compile-bytecode && rm /bin/uv
ENV PATH="/app/.venv/bin:$PATH"
CMD ["beach-bot", "--sync"]
