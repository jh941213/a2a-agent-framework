# Multi-stage build for Agent Services
FROM python:3.12-slim AS base

WORKDIR /app

# Install uv
RUN pip install --no-cache-dir uv

# Copy dependency files
COPY pyproject.toml uv.lock ./

# Install dependencies
RUN uv sync --frozen --no-dev

# Production stage
FROM python:3.12-slim

WORKDIR /app

# Install Node.js (for MCP servers like Tavily)
RUN apt-get update && \
    apt-get install -y curl && \
    curl -fsSL https://deb.nodesource.com/setup_20.x | bash - && \
    apt-get install -y nodejs && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# Copy dependencies from base
COPY --from=base /app/.venv /app/.venv

# Copy source code
COPY src/ ./src/
COPY mcp.json ./mcp.json

# Set Python path
ENV PYTHONPATH=/app
ENV PATH="/app/.venv/bin:$PATH"

# Default command (override in docker-compose)
CMD ["python", "-m", "uvicorn", "src.services.orchestrator:app", "--host", "0.0.0.0", "--port", "8000"]
