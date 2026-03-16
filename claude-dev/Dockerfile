FROM node:20

# Python + venv for MCP servers
RUN apt-get update && \
    apt-get install -y python3 python3-venv && \
    python3 -m venv /opt/venv && \
    /opt/venv/bin/pip install requests python-dotenv mcp && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

# Claude Code (native installer)
RUN curl -fsSL https://claude.ai/install.sh | bash

# Non-root user
RUN useradd -m -s /bin/bash claude && \
    cp -rL /root/.local /home/claude/.local && \
    chown -R claude:claude /home/claude

COPY entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod +x /usr/local/bin/entrypoint.sh

USER claude
ENV PATH="/home/claude/.local/bin:$PATH"

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
WORKDIR /workspace
