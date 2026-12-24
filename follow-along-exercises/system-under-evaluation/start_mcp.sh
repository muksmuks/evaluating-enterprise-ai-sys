#!/usr/bin/env bash
# Start the Kestrelmark workbench MCP server and print how to connect a host to it.
#   ./start_mcp.sh                 streamable HTTP on http://127.0.0.1:8765/mcp
#   ./start_mcp.sh --port 9000     another port
#   ./start_mcp.sh --ttl 120       sandboxes live 120 s instead of 600 s
#   ./start_mcp.sh --stdio         MCP over stdin/stdout, for hosts that launch the server themselves
#   ./start_mcp.sh --manifest      print the manifest and exit
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(dirname "$HERE")"
PY="$ROOT/.venv/bin/python"
[ -x "$PY" ] || { echo "No .venv found: run $ROOT/setup.sh first." >&2; exit 1; }

case " $* " in
  *" --stdio "*|*" --manifest "*) exec "$PY" -m kestrel_mcp "$@" ;;
esac

PORT=8765
args=("$@")
for i in "${!args[@]}"; do [ "${args[$i]}" = "--port" ] && PORT="${args[$((i+1))]}"; done
URL="http://127.0.0.1:$PORT/mcp"

cat >&2 <<INFO
Connect a host to $URL
  Claude Code      claude mcp add --transport http kestrelmark $URL
  Claude Desktop   Settings > Developer > Edit Config, add under "mcpServers":
                     "kestrelmark": {"command": "$HERE/start_mcp.sh", "args": ["--stdio"]}
  OpenAI Codex     ~/.codex/config.toml:
                     [mcp_servers.kestrelmark]
                     command = "$HERE/start_mcp.sh"
                     args = ["--stdio"]
  OpenAI Agents SDK  MCPServerStreamableHttp(params={"url": "$URL"})
  MCP Inspector    npx @modelcontextprotocol/inspector   (transport: Streamable HTTP, URL above)
Hosted model APIs that call MCP servers from their own cloud need a public HTTPS URL, not 127.0.0.1.

INFO
exec "$PY" -m kestrel_mcp "$@"
