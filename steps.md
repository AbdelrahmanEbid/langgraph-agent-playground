# syntax=docker/dockerfile:1
ARG TARGETPLATFORM=linux/amd64
FROM --platform=$TARGETPLATFORM langchain/langgraph-api:3.12@sha256:e16870b99690c944706cf5964fe3aa4c30158ff4611e41f6329f78f6fb3c3383 AS base

# Set timezone
ENV TZ=Europe/Berlin
RUN ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone

# Create work directory
WORKDIR /app

# Stage 1: Install dependencies
FROM base AS dependencies

# Copy requirements first for better caching
COPY deploy/config/requirements.minimal.txt /app/requirements.txt

# Install Python dependencies
RUN PYTHONDONTWRITEBYTECODE=1 pip install --no-cache-dir \
    -c /api/constraints.txt \
    -r /app/requirements.txt

# Stage 2: Setup overrides and source
FROM dependencies AS application

COPY deploy/overrides/ /app/overrides/

# Copy overrides to SITE-PACKAGES (where Python actually imports from)
# The /api/ directory is NOT in Python path - site-packages is!
RUN cp /app/overrides/validation.py /usr/local/lib/python3.12/site-packages/langgraph_license/validation.py && \
    cp /app/overrides/metdata.py /usr/local/lib/python3.12/site-packages/langgraph_api/metadata.py && \
    cp /app/overrides/ui.py /usr/local/lib/python3.12/site-packages/langgraph_api/js/ui.py && \
    # Also clear any cached .pyc files to force recompilation
    find /usr/local/lib/python3.12/site-packages/langgraph_license -name "*.pyc" -delete && \
    find /usr/local/lib/python3.12/site-packages/langgraph_api -name "*.pyc" -delete && \
    rm -rf /usr/local/lib/python3.12/site-packages/langgraph_license/__pycache__ && \
    rm -rf /usr/local/lib/python3.12/site-packages/langgraph_api/__pycache__

# Copy entire project structure
COPY . /app/

# Create UI directories
RUN mkdir -p /app/src/.langgraph_api/ui/public

# Create a simple placeholder index.html while UI bundler builds
RUN printf '%s\n' \
    '<!DOCTYPE html>' \
    '<html>' \
    '<head>' \
    '    <title>LangGraph UI Loading...</title>' \
    '    <style>' \
    '        body { font-family: Arial, sans-serif; text-align: center; padding: 50px; }' \
    '        .loader { border: 4px solid #f3f3f3; border-top: 4px solid #3498db; border-radius: 50%; width: 40px; height: 40px; animation: spin 2s linear infinite; margin: 20px auto; }' \
    '        @keyframes spin { 0%% { transform: rotate(0deg); } 100%% { transform: rotate(360deg); } }' \
    '    </style>' \
    '</head>' \
    '<body>' \
    '    <h1>LangGraph UI</h1>' \
    '    <div class="loader"></div>' \
    '    <p>UI bundler is building the interface...</p>' \
    '    <p>Please refresh in a moment.</p>' \
    '    <script>' \
    '        setTimeout(function(){ window.location.reload(); }, 5000);' \
    '    </script>' \
    '</body>' \
    '</html>' > /app/src/.langgraph_api/ui/public/index.html

# Setup project configuration
RUN set -ex && \
    for line in '[project]' \
    'name = "project"' \
    'version = "0.1"' \
    '[tool.setuptools.package-data]' \
    '"*" = ["**/*"]'; do \
    echo "$line" >> /app/pyproject.toml; \
    done

# Environment variables
ENV LANGCHAIN_TRACING_V2=false
ENV BYPASS_LICENSE_CHECK=true
ENV BYPASS_METADATA_SUBMISSION=true
ENV PYTHONPATH=/app

# Set working directory
WORKDIR /app/src

# # Health check
# HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
#     CMD curl -f http://localhost:8000/ok || exit 1

EXPOSE 8000

# Use LangGraph API entry point instead of direct uvicorn
# This ensures LangGraph routes are registered along with custom routes
# The base image uses /storage/entrypoint.sh as ENTRYPOINT, so we just need CMD
CMD ["--config", "/app/langgraph.json"]



# PostgreSQL Database with vector extension - Optimized for LangGraph
  agent_postgres:
    container_name: agent_postgres
    image: pgvector/pgvector:pg15
    environment:
      POSTGRES_DB: ${POSTGRES_DB:-langgraph}
      POSTGRES_USER: ${POSTGRES_USER:-langgraph}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:-langgraph}
    ports:
      - "${POSTGRES_PORT:-5436}:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    # PostgreSQL performance tuning
    command: >
      postgres
      -c max_connections=200
      -c shared_buffers=256MB
      -c effective_cache_size=768MB
      -c work_mem=16MB
      -c maintenance_work_mem=128MB
      -c random_page_cost=1.1
      -c effective_io_concurrency=200
      -c min_wal_size=1GB
      -c max_wal_size=2GB
      -c checkpoint_completion_target=0.9
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER:-langgraph} -d ${POSTGRES_DB:-langgraph}"]
      interval: 5s
      timeout: 5s
      retries: 5
    restart: unless-stopped
    networks:
      - default
      - clusterix_agent
    deploy:
      resources:
        limits:
          memory: 1G
        reservations:
          memory: 256M

  # Redis Cache - Shared across all API instances (Optimized)
  agent_redis:
    image: redis:7-alpine
    command: redis-server --maxmemory 256mb --maxmemory-policy allkeys-lru
    ports:
      - "${REDIS_PORT:-6379}:6379"
    container_name: agent_redis
    volumes:
      - redis_data:/data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
      timeout: 5s
      retries: 5
    restart: unless-stopped
    networks:
      - default
      - clusterix_agent

  # LangGraph API - Scalable stateless instances
  # Remove container_name to allow multiple replicas
  # Scale with: docker-compose up --scale agent_api=3
  agent_api:
    build:
      context: .
      dockerfile: deploy/docker/Dockerfile.langgraph
    # Remove fixed port mapping - let Docker assign random ports
    expose:
      - "8000"
    environment:
      LANGSERVE_GRAPHS: "${LANGSERVE_GRAPHS:-{}}"
      LANGGRAPH_AUTH: "${LANGGRAPH_AUTH}"
      LANGGRAPH_STORE: "${LANGGRAPH_STORE}"
      LANGGRAPH_CHECKPOINTER: "${LANGGRAPH_CHECKPOINTER}"
      LANGGRAPH_HTTP: "${LANGGRAPH_HTTP}"
      LANGGRAPH_UI_BUNDLER: "${LANGGRAPH_UI_BUNDLER:-true}"

      # Concurrent runs per instance (default: 10)
      LANGGRAPH_CONCURRENT_RUNS: "${LANGGRAPH_CONCURRENT_RUNS:-20}"
      
      # Python performance optimizations
      PYTHONUNBUFFERED: "1"
      PYTHONDONTWRITEBYTECODE: "1"
    env_file:
      - .env
    depends_on:
      agent_postgres:
        condition: service_healthy
      agent_redis:
        condition: service_healthy
    restart: unless-stopped
    networks:
      - default
      - clusterix_agent
    # Optimized resource limits for production
    deploy:
      resources:
        limits:
          memory: 4G
          cpus: '2'
        reservations:
          memory: 1G
          cpus: '0.5'