# Runs the client of Listing 3.1 from another folder, where `python -m ch02.server` cannot find ch02.
# Book: Chapter 3, section 3.7
# Run: sh ch03/wrong_folder.sh
REPO=$(pwd)
cd "${TMPDIR:-/tmp}"
# keep the two lines that matter; drop the folder names and the traceback frames
"$REPO/.venv/bin/python" "$REPO/ch03/client.py" 2>&1 \
  | grep -E "No module named|MCPError: Connection closed" \
  | sed -E 's/^.*(Error while|mcp\.shared)/\1/' | LC_ALL=C sort -u
