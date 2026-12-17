# Starts the Web Inspector for ten seconds without opening a browser; prints its banner with the token hidden.
# Book: Chapter 3, section 3.6
# Run: sh ch03/web.sh
mkdir -p .state
MCP_AUTO_OPEN_ENABLED=false npx -y @modelcontextprotocol/inspector@2.19.0 \
  uv run python -m ch02.server > .state/web.log 2>&1 &
sleep 10
pkill -P $! ; kill $! 2>/dev/null
sed -E 's/(TOKEN=|token: )[A-Za-z0-9_-]+/\1<hidden>/' .state/web.log
