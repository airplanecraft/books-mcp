# Lists the tools of the chapter 2 server with the Inspector's command-line client.
# Book: Chapter 3, section 3.2
# Run: sh ch03/inspect.sh
set -e
node --version
npx -y @modelcontextprotocol/inspector@2.19.0 --cli \
  uv run python -m ch02.server --method tools/list
