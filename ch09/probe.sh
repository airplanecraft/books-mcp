# Talks to the shop's server over Streamable HTTP with curl, one case of chapter 9 per run.
# Book: Chapter 9, section 9.2
# Run: sh ch09/probe.sh ok
# Cases: ok, ask, errors, stream, cancel, state, older, listen. The script starts its own
# servers on 127.0.0.1 (port 8765, and 8766 for "state"), prints what curl got, stops
# the servers and prints their logs. Dates, client ports and random values are hidden.
CASE=${1:-ok}
V=2026-07-28
ACCEPT="application/json, text/event-stream"
LOGS=.state/http
mkdir -p $LOGS && : > $LOGS/pids && : > $LOGS/names && uv run python -m brackenfold.seed > /dev/null

start() {  # $1 a name for the log, $2 the port, then settings for the server
  name=$1 port=$2; shift 2; : > $LOGS/$name.log; echo $name >> $LOGS/names
  env BRACKENFOLD_PORT=$port "$@" uv run python -m brackenfold.http >> $LOGS/$name.log 2>&1 & echo $! >> $LOGS/pids
  until grep -q "startup complete" $LOGS/$name.log; do sleep 0.2; done
}
stop() { kill $(cat $LOGS/pids) 2> /dev/null; : > $LOGS/pids; sleep 1; }

# region: send
send() {  # $1 the port, then more curl options: one HTTP POST, headers shown
  port=$1; shift
  curl -s -i "http://127.0.0.1:$port/mcp" \
    -H "Content-Type: application/json" -H "Accept: $ACCEPT" "$@"
}
call() {  # $1 id, $2 tool, $3 arguments, $4 more params, $5 version, $6 more _meta
  echo '{"jsonrpc":"2.0","id":'$1',"method":"tools/call","params":'\
'{"name":"'$2'","arguments":'$3${4:+,$4}',"_meta":'\
'{"io.modelcontextprotocol/protocolVersion":"'${5:-$V}'",'\
'"io.modelcontextprotocol/clientCapabilities":{"elicitation":{"form":{}}}'\
${6:+,$6}'}}}'
}
tool() {  # $1 the port, $2 the tool, $3 the body, then more curl options
  port=$1 name=$2 body=$3; shift 3
  send $port -H "MCP-Protocol-Version: $V" -H "Mcp-Method: tools/call" \
    -H "Mcp-Name: $name" -d "$body" "$@"
}
# endregion

clean() { tr -d '\r' | grep -v -i '^date:\|^server:\|^content-length:'; }
brief() { clean | grep -i '^HTTP\|^allow\|^mcp-session\|^[{I]' | paste -s -d ' ' - |
  sed -E 's/(.{200}).+/\1 .../; s/(mcp-session-id: )[0-9a-f]+/\1(random)/'; }
clock() { perl -MTime::HiRes=time -ne 'BEGIN { $| = 1; $t = time } s/\r//;
  printf "%.0f s: %s", time - $t, $_ if /^(HTTP|content-type|x-accel|data|\{)/i'; }
logs() { stop; for n in $(cat $LOGS/names); do echo "-- server log $n"; grep -v \
  'process \[\|Waiting for\|Uvicorn running\|complete\.\|Shutting\|manager' $LOGS/$n.log |
  grep -v "$HIDE" | sed -E 's/127\.0\.0\.1:[0-9]+ -/127.0.0.1:(port) -/; s/[0-9a-f]{32}/(random)/'; done; }
row() { printf '%-15s ' "$1"; shift; send 8765 "$@" | brief; }
bad() {  # $1 a name, $2 version header, $3 Mcp-Name, $4 version in _meta, more options
  n=$1 h=$2 m=$3 b=$4; shift 4; row $n -H "MCP-Protocol-Version: $h" \
    -H "Mcp-Method: tools/call" -H "Mcp-Name: $m" -d "$(call 1 search_plants "$LAV" "" $b)" "$@"
}
round() {  # $1 the port, $2 the id, $3 the order key's number, $4 requestState
  tool $1 place_order "$(call $2 place_order "${ORDER}$3\"}" "${4:+$REPLY\"$4\"}")"; }
first() { round "$@" | sed -n 's/.*"requestState":"\([^"]*\)".*/\1/p'; }

LAV='{"query":"Hidcote"}'
ORDER='{"sku":"LAV-HID","store":"Millbeck","quantity":1,"customer":"alice","order_key":"AL-'
REPLY='"inputResponses":{"brackenfold.orders:ask_to_confirm":{"action":"accept",'\
'"content":{"deliver_on":"2027-03-01"}}},"requestState":'
H="MCP-Protocol-Version: $V"
HIDE="INFO:\|lifespan"  # access log and lifespan lines: only where a case needs them
start a 8765
case $CASE in
  ok) HIDE="^$"; tool 8765 search_plants "$(call 1 search_plants "$LAV")" | clean; echo;;
  ask) HIDE=lifespan; uv run python -m ch09.ask;;  # the model, through our host
  errors)
    row no-method -H "$H" -H "Mcp-Name: search_plants" -d "$(call 1 search_plants "$LAV")"
    bad wrong-name $V get_stock $V
    bad header-2099 2099-01-01 search_plants $V
    bad both-2099 2099-01-01 search_plants 2099-01-01
    row no-such-method -H "$H" -H "Mcp-Method: plants/water" \
      -d "$(call 1 search_plants "$LAV" | sed 's#tools/call#plants/water#')"
    row get -H "$H"
    bad bad-origin $V search_plants $V -H "Origin: http://evil.example"
    bad bad-host $V search_plants $V -H "Host: evil.example:8765"
    bad both-bad $V search_plants $V -H "Host: evil.example:8765" -H "Origin: http://evil.example"
    ACCEPT=application/json; bad json-only $V search_plants $V;;
  stream|cancel)  # export_orders: 8 orders, one second each (chapter 8)
    [ $CASE = cancel ] && LIMIT="--max-time 3.5" || LIMIT=""
    # region: stream
    TOKEN='"progressToken":"tok-1"'
    tool 8765 export_orders "$(call 2 export_orders '{}' '' '' "$TOKEN")" -N $LIMIT | clock
    # endregion
    [ $CASE = cancel ] && { echo "curl gave up after 3.5 s"; HIDE=lifespan; logs; exit; }
    echo "== without one"; tool 8765 export_orders "$(call 3 export_orders '{}')" -N | clock
    echo;;
  state)  # place_order's two rounds (chapter 7) on two copies of the server
    start b 8766
    STATE=$(first 8765 1 1)
    echo "round 1 at 8765: input_required, requestState ${STATE%%.*}.(sealed, not shown)"
    printf "round 2 at 8766: "; round 8766 2 1 "$STATE" | brief
    BAD=$(echo $STATE | perl -pe 'substr($_, 40, 1) = substr($_, 40, 1) eq "A" ? "B" : "A"')
    printf "one character changed, at 8765: "; round 8765 3 1 "$BAD" | brief
    printf "round 2 at 8765: "; round 8765 4 1 "$STATE" | brief
    echo "== both copies again, with one BRACKENFOLD_STATE_SECRET"; stop
    SECRET=$(openssl rand -hex 32)  # 64 characters, never printed
    start a2 8765 BRACKENFOLD_STATE_SECRET=$SECRET; start b2 8766 BRACKENFOLD_STATE_SECRET=$SECRET
    STATE=$(first 8765 5 2)
    printf "round 1 at 8765, round 2 at 8766: "; round 8766 6 2 "$STATE" | brief;;
  older) row get-no-header;;  # no MCP-Protocol-Version header: the handshake era's transport
  listen)  # a stream of change notifications, closed by curl after 2 seconds
    send 8765 -N --max-time 2 -H "$H" -H "Mcp-Method: subscriptions/listen" -d \
'{"jsonrpc":"2.0","id":9,"method":"subscriptions/listen","params":{"notifications":'\
'{"toolsListChanged":true,"resourcesListChanged":true},"_meta":'\
'{"io.modelcontextprotocol/protocolVersion":"'$V'","io.modelcontextprotocol/clientCapabilities":{}}}}' | clock;;
esac
logs
