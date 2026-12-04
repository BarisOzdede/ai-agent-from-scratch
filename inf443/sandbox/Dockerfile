# Local sandbox image: Python + the data/plotting libraries agents usually need.
FROM python:3.13-slim

# Libraries available to agent-written code (similar to E2B's code interpreter)
RUN pip install --no-cache-dir \
    numpy pandas matplotlib scipy scikit-learn requests openpyxl

# Run as an unprivileged user, never as root
RUN useradd --create-home --uid 1000 sandbox
WORKDIR /workspace
COPY server.py /app/server.py

USER sandbox
ENV PYTHONUNBUFFERED=1 \
    MPLCONFIGDIR=/tmp/matplotlib \
    HOME=/tmp

EXPOSE 8000
CMD ["python", "/app/server.py"]
