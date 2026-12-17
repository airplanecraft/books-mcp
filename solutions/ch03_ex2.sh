# Exercise 3.2: call search_plants with an argument from the Inspector CLI, in the default era and in modern.
# Book: Chapter 3, section 3.9
# Run: sh solutions/ch03_ex2.sh
set -e
for flag in "" "--protocol-era modern"; do
  echo "== flags: ${flag:-none}"
  npx -y @modelcontextprotocol/inspector@2.19.0 --cli uv run python -m ch02.server \
    --method tools/call --tool-name search_plants --tool-arg query=ros $flag
done
