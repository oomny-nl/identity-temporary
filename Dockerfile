FROM python:3.13-slim-bookworm@sha256:e7eb637a371cde6969075753238611dfda78dc9eeea4b5790708ebf4f1addee7 AS lab
WORKDIR /lab
COPY requirements.lock .
RUN pip install --no-cache-dir --require-hashes -r requirements.lock
COPY . .
USER 10001
ENV HOME=/tmp RUFF_CACHE_DIR=/tmp/ruff PYTEST_ADDOPTS=-o\ cache_dir=/tmp/pytest PYTHONDONTWRITEBYTECODE=1

FROM openbao/openbao:2.7.4@sha256:6e7c059d654591ae0bc342e9d86d7f8e8c63ecc3353d1b7ea9087da302969908 AS server
FROM lab AS with-bao
COPY --from=server /usr/bin/bao /usr/local/bin/bao

FROM lab AS standard
