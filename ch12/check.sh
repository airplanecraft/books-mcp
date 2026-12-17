# One command before every commit, or as a CI job: the offline tests, then the Inspector in both eras.
# Book: Chapter 12, section 12.7
# Run: sh ch12/check.sh
# region: check
set -e  # stop at the first command that fails
uv run pytest -q -p no:cacheprovider  # ① every test, offline
command -v npx > /dev/null || { echo "no Node: no Inspector"; exit 0; }  # ②
for era in legacy modern; do  # ③ a real client over stdio, in each era
  npx -y @modelcontextprotocol/inspector@2.19.0 --cli \
    uv run python -m brackenfold.server --method tools/list --protocol-era $era |
  uv run python -c "import json, sys; n = len(json.load(sys.stdin)['tools'])
print('$era:', n, 'tools'); sys.exit(n != 9)"  # ④ nine, as promised
done
echo "check: ok"
# endregion
