# Claude Code — Isolated Docker Environment

An isolated environment for running Claude Code inside a Docker container with read-only access to GitLab and an MCP server for Jira.

## Requirements

- Docker Desktop
- GitLab account with a read-only token (scope: `read_repository`, role: Reporter)

## Setup

### 1. Fill in `.env`

```bash
cp .env.example .env
```

```env
GIT_TOKEN=glpat-xxxxxxxxxxxxx       # GitLab Personal Access Token (read_repository)
GITLAB_HOST=gitlab.example.com      # GitLab host
WORKSPACE_PATH=~/Git-projects       # Path to your projects folder
```

### 2. Fill in MCP Jira `.env`

```bash
cp mcp-servers/jira/.env.example mcp-servers/jira/.env
```

```env
JIRA_URL=https://jira.example.com
JIRA_USERNAME=your_username
JIRA_PASSWORD=your_password
JIRA_JQL=project = PROJ AND assignee = currentUser()
```

### 3. Build and run

```bash
docker compose build --no-cache
docker compose up -d
```

### 4. Add MCP Jira server to Claude Code

```bash
docker exec -it claude-dev claude mcp add --transport stdio -s project jira -- /opt/venv/bin/python /mcp/jira/server.py
```

### 5. Launch Claude Code

```bash
docker exec -it claude-dev claude --dangerously-skip-permissions
```

## Architecture

- **Dockerfile** — image based on `node:20` with Python venv and Claude Code
- **entrypoint.sh** — configures git credentials on each container start
- **docker-compose.yml** — service with project mounting, MCP servers, and security hardening
- **mcp-servers/jira/** — MCP server for Jira (get_my_tasks, get_issue, search_issues, add_comment)

## Security

### Git token

The GitLab token is **not stored in the image**. It is passed via `environment` in docker-compose and configured in `entrypoint.sh` on each container start. The image can be safely pushed to a registry.

### Non-root user

The container runs as the `claude` user, not root. This reduces the risk of container escape through Docker runtime vulnerabilities.

### Read-only filesystem

`read_only: true` — the container's root filesystem is read-only. Claude cannot install packages (`apt`, `npm`, `pip`), modify system configs, or download/save scripts.

Exceptions (writable):
- `/workspace` — bind mount with projects from `WORKSPACE_PATH`
- `/home/claude` — named volume for Claude Code configs (persists between restarts)
- `/tmp` — tmpfs in RAM (cleared on restart)

### Capabilities

`cap_drop: ALL` — all Linux capabilities are dropped. The container runs with minimal privileges.

`no-new-privileges` — prevents processes from escalating privileges via setuid binaries.

## Usage

```bash
# Start
docker compose up -d

# Stop (volumes are preserved)
docker compose down

# Stop and remove volumes (clean start)
docker compose down -v

# Rebuild after changes
docker compose build --no-cache

# View logs
docker logs claude-dev
```
