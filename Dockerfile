FROM python:3.13-slim

WORKDIR /app

COPY pyproject.toml ./
COPY src ./src
RUN pip install --no-cache-dir .

# não rodar como root; o usuário precisa gravar em data/
RUN useradd --create-home app && mkdir data && chown app data
USER app

CMD ["python", "-m", "src.main"]