# Runs the same Inspector command in its default era and with --protocol-era modern, through the tap.
# Book: Chapter 3, section 3.5
# Run: sh ch03/inspector_eras.sh
set -e
INSPECTOR="npx -y @modelcontextprotocol/inspector@2.19.0 --cli"
$INSPECTOR --help | grep -A 4 -e "--protocol-era"
mkdir -p .state
for flag in "" "--protocol-era modern"; do
  : > .state/wire.log
  echo "== Inspector, flags: ${flag:-none}"
  $INSPECTOR uv run python -m ch03.tap ch02.server --method tools/list $flag > /dev/null
  # the first line and any error in full, the others cut at 72 characters
  awk 'NR == 1 || /"error"/ { print; next } { print substr($0, 1, 72) }' .state/wire.log
done
