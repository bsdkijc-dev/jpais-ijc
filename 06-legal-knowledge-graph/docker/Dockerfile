FROM python:3.11-slim

WORKDIR /app/06-legal-knowledge-graph

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV PYTHONPATH=/app/06-legal-knowledge-graph
CMD ["python3", "scripts/validate_graph.py"]
