# LangGraph AI Agent API

A scalable LangGraph API deployment using Docker Compose with PostgreSQL and Redis.

## Project Structure

```
.
├── deploy/
│   ├── config/
│   │   └── requirements.minimal.txt    # Python dependencies
│   ├── docker/
│   │   └── Dockerfile.langgraph       # Multi-stage Docker build
│   └── overrides/                     # LangGraph overrides for local deployment
│       ├── validation.py              # License validation bypass
│       ├── metdata.py                 # Metadata submission bypass
│       └── ui.py                      # UI configuration
├── src/                               # Your agent source code goes here
├── docker-compose.yml                 # Docker Compose configuration
├── langgraph.json                     # LangGraph configuration
├── .env                               # Environment variables (customize this!)
└── README.md                          # This file
```

## Prerequisites

- Docker and Docker Compose installed
- (Optional) Docker network `clusterix_agent` created: 
  ```bash
  docker network create clusterix_agent
  ```

## Quick Start

1. **Configure environment variables**
   
   Edit `.env` file to set your API keys and configuration:
   ```bash
   OPENAI_API_KEY=your_key_here
   LANGCHAIN_API_KEY=your_key_here
   # Adjust other settings as needed
   ```

2. **Build and start services**
   
   ```bash
   docker-compose up -d
   ```

3. **Scale the API instances** (optional)
   
   ```bash
   docker-compose up --scale agent_api=3 -d
   ```

4. **Check service health**
   
   ```bash
   docker-compose ps
   docker-compose logs -f agent_api
   ```

5. **Access the API**
   
   - API endpoints: `http://localhost:8000`
   - LangGraph UI: `http://localhost:8000` (when bundler builds)

## Services

### PostgreSQL (agent_postgres)
- **Port**: 5436 (configurable via `POSTGRES_PORT`)
- **Database**: langgraph
- **Features**: pgvector extension, optimized for LangGraph
- **Performance**: Tuned for concurrent operations

### Redis (agent_redis)
- **Port**: 6379 (configurable via `REDIS_PORT`)
- **Cache Policy**: allkeys-lru with 256MB max memory
- **Usage**: Shared cache across API instances

### LangGraph API (agent_api)
- **Port**: 8000 (auto-assigned when scaled)
- **Scaling**: Stateless design, horizontally scalable
- **Concurrent Runs**: 20 per instance (configurable)
- **Resources**: 4GB RAM limit, 2 CPU limit

## Development

### Adding Your Agent Code

Place your agent code in the `src/` directory:

```bash
mkdir -p src
# Add your agent implementation files
```

Update `langgraph.json` to reference your graphs:

```json
{
  "graphs": {
    "my_agent": "./src/agent.py:graph"
  }
}
```

### Running Tests

```bash
# Run a specific service command
docker-compose exec agent_api pytest

# View logs
docker-compose logs -f agent_api
```

### Rebuilding After Changes

```bash
docker-compose up --build -d
```

## Configuration

### Environment Variables

Key environment variables in `.env`:

- **Database**: `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_PORT`
- **Redis**: `REDIS_PORT`
- **LangGraph**: `LANGGRAPH_CONCURRENT_RUNS`, `LANGGRAPH_UI_BUNDLER`
- **API Keys**: `OPENAI_API_KEY`, `LANGCHAIN_API_KEY`
- **Bypass Flags**: `BYPASS_LICENSE_CHECK`, `BYPASS_METADATA_SUBMISSION`

### Resource Limits

Adjust in `docker-compose.yml`:

```yaml
deploy:
  resources:
    limits:
      memory: 4G
      cpus: '2'
```

## Troubleshooting

### UI Not Loading
The UI bundler builds on first start. Wait a moment and refresh. Check logs:
```bash
docker-compose logs agent_api | grep -i "ui"
```

### Database Connection Issues
Ensure PostgreSQL is healthy:
```bash
docker-compose ps agent_postgres
docker-compose exec agent_postgres pg_isready
```

### Port Conflicts
Change ports in `.env`:
```bash
POSTGRES_PORT=5437
REDIS_PORT=6380
```

## Production Considerations

1. **Security**
   - Change default passwords in `.env`
   - Use secrets management (Docker secrets, Vault, etc.)
   - Enable authentication: set `LANGGRAPH_AUTH`

2. **Monitoring**
   - Add health check endpoints
   - Set up logging aggregation
   - Monitor resource usage

3. **Backup**
   - Backup PostgreSQL data: `docker-compose exec agent_postgres pg_dump`
   - Backup Redis if persistence is needed

## Stopping Services

```bash
# Stop services
docker-compose stop

# Stop and remove containers
docker-compose down

# Stop and remove containers, volumes, and networks
docker-compose down -v
```

## License

Configure according to your project requirements.
