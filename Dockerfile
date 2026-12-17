FROM python:3.13-slim-bookworm@sha256:f0fa218d5b06f9b9235024fa061cde2cb141f726de52134471053d2d9b5324a3 AS lab
WORKDIR /lab
COPY requirements.lock .
RUN pip install --no-cache-dir --require-hashes -r requirements.lock
COPY . .
USER 10001
ENV HOME=/tmp RUFF_CACHE_DIR=/tmp/ruff PYTEST_ADDOPTS=-o\ cache_dir=/tmp/pytest PYTHONDONTWRITEBYTECODE=1

FROM openbao/openbao:2.7.3@sha256:ba4b133eb9586630024e71a617e66f37f29cc3534cdd46a6233e098ceded8dc9 AS server
FROM lab AS with-bao
COPY --from=server /usr/bin/bao /usr/local/bin/bao

FROM lab AS standard
