# CAMEL-AI + Civic MCP Hub

Connect [CAMEL-AI](https://github.com/camel-ai/camel) agents to [Civic's MCP Hub](https://docs.civic.com/civic/recipes/camel-ai) — giving your agents access to 85 MCP servers with built-in security, auditability, and access control.

## Prerequisites

- Python 3.10+
- A Civic account and token — get one at [nexus.civic.com](https://nexus.civic.com)
- An Anthropic API key

## Setup

```bash
# Clone and enter the repo
git clone https://github.com/titus-civic/camel-ai-reference-implementation-civic
cd camel-ai-reference-implementation-civic

# Create a virtual environment (recommended)
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
pip install -e .

# Copy and fill in env vars
cp .env.example .env
```

Edit `.env`:

```
CIVIC_TOKEN=your_civic_token_here
CIVIC_URL=https://nexus.civic.com/hub/mcp
ANTHROPIC_API_KEY=your_anthropic_api_key_here
```

## Usage

### Run the basic agent

```bash
python main.py
```

This connects to Civic's MCP Hub, lists the loaded tools, and asks a single question.

### Run the chat server

```bash
uvicorn chat:app --reload
```

Then open [http://localhost:8000](http://localhost:8000) for an interactive chat UI.

## Key Implementation Notes

- Initialize with `MCPClient(config=ServerConfig(url=..., headers=...))`.
- Use `MCPToolkit(clients=[client])` to wrap the client.
- Call `await toolkit.connect()` before use and `await toolkit.disconnect()` when done — the toolkit does **not** support use as an async context manager; use `try/finally` instead.
- In the FastAPI server, the lifespan handler manages connect/disconnect so the connection stays alive across requests.
- A new `ChatAgent` is created per request in the `/chat` endpoint to avoid state leakage between sessions.

## Learn More

Full integration guide: [https://docs.civic.com/civic/recipes/camel-ai](https://docs.civic.com/civic/recipes/camel-ai)
