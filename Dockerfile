FROM python:3.12-slim

WORKDIR /app
COPY server.py /app/server.py

ENV PYTHONUNBUFFERED=1
ENV PLEASANT_MCP_URL=https://newclinicfeed.com/mcp

CMD ["python3", "/app/server.py"]
