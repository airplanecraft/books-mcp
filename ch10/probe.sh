# Talks to the protected shop and the demo issuer with curl, one case of chapter 10 per run.
# Book: Chapter 10, section 10.2
# Run: sh ch10/probe.sh discover
# Cases: discover, calls, state, wrong-mount; alice, sam and ask run ch10/host.py (the model). The script
# starts the demo issuer (port 8790) and the shop's server (port 8765), prints what curl got,
# stops both and prints their logs. Tokens, codes and client ports are hidden.
CASE=${1:-discover}
V=2026-07-28 ISS=http://127.0.0.1:8790 URL=http://127.0.0.1:8765/mcp
BACK=http://127.0.0.1:8799/callback LOGS=.state/http
mkdir -p $LOGS && : > $LOGS/pids && : > $LOGS/names && uv run python -m brackenfold.seed > /dev/null
start() {  # $1 a name for the log, $2 the module to run; waits until it listens
  : > $LOGS/$1.log; echo $1 >> $LOGS/names; uv run python -m $2 >> $LOGS/$1.log 2>&1 & echo $! >> $LOGS/pids
  until grep -q "startup complete" $LOGS/$1.log; do sleep 0.2; done; }

# region: token
token() {  # $1 who, $2 scopes, $3 resource: the code flow by hand, with PKCE
  VERIFIER=$(openssl rand -hex 32)  # ① a secret only this script knows
  CHALLENGE=$(printf %s $VERIFIER | openssl dgst -sha256 -binary |
    base64 | tr '+/' '-_' | tr -d '=')  # ② its SHA-256, sent ahead
  REDIRECT=$(curl -s -o /dev/null -w '%{redirect_url}' $ISS/authorize \
    -d client_id=brackenfold-host -d redirect_uri=$BACK -d state=s1 \
    -d code_challenge=$CHALLENGE -d code_challenge_method=S256 \
    --data-urlencode "scope=$2" -d resource=$3 -d username=$1)  # ③
  CODE=$(echo $REDIRECT | sed 's/.*code=\([^&]*\).*/\1/')
  curl -s $ISS/token -d grant_type=authorization_code -d code=$CODE \
    -d code_verifier=$VERIFIER -d client_id=brackenfold-host \
    -d redirect_uri=$BACK -d resource=$3 |  # ④ the verifier proves it
    sed 's/.*"access_token":"\([^"]*\)".*/\1/'
}
# endregion

call() {  # $1 token or "", $2 tool or "" (tools/list), $3 arguments, $4 id, $5 more params, $6 Mcp-Name
  M=tools/call P='"name":"'$2'","arguments":'$3,$5; [ -z "$2" ] && M=tools/list P=
  curl -s -i $URL -H "Content-Type: application/json" -H "Accept: application/json, text/event-stream" \
    -H "MCP-Protocol-Version: $V" -H "Mcp-Method: $M" ${2:+-H} ${2:+"Mcp-Name: ${6:-$2}"} \
    ${1:+-H} ${1:+"Authorization: Bearer $1"} -d '{"jsonrpc":"2.0","id":'${4:-1}',"method":"'$M'",'\
'"params":{'"$P"'"_meta":{"io.modelcontextprotocol/protocolVersion":"'$V'",'\
'"io.modelcontextprotocol/clientCapabilities":{"elicitation":{"form":{}}}}}}' |
    tr -d '\r' | grep -i '^HTTP\|^www-auth\|^{' | paste -s -d ' ' - |
    awk -v n=${CUT:-240} '{ print (length($0) > n ? substr($0, 1, n) " ..." : $0) }'
}
claims() { uv run python -c "import jwt, sys; c = jwt.decode(sys.argv[1], options={'verify_signature': False}); c.update(iat='(time)', exp=f'iat + {c[\"exp\"] - c[\"iat\"]}', jti='(random)'); print(c)" $1; }
logs() { kill $(cat $LOGS/pids) 2> /dev/null; sleep 1; for n in $(cat $LOGS/names); do echo "-- log $n"
  grep -v 'process \[\|Waiting for\|Uvicorn running\|complete\.\|Shutting\|session manager\|lifespan' $LOGS/$n.log |
    grep -v "$HIDE" | sed -E 's/127\.0\.0\.1:[0-9]+ -/127.0.0.1:(port) -/; s/=[A-Za-z0-9_-]{20,}/=(random)/g'
  done; }

STOCK='{"sku":"ROS-OFF","store":"Harlow Road","units":24}' ROSE='{"sku":"ROS-OFF"}' HIDE="INFO:"
start issuer authserver.issuer; [ $CASE = wrong-mount ] && start server 'uvicorn --factory ch10.wrong_mount:wrong_app --port 8765' || start server brackenfold.auth
case $CASE in
  discover)
    printf "no token: "; CUT=99999 call "" get_stock $ROSE
    for P in /mcp ""; do echo "metadata at /.well-known/oauth-protected-resource$P:"
      curl -s -w ' %{http_code}\n' http://127.0.0.1:8765/.well-known/oauth-protected-resource$P; done
    echo "the issuer's metadata:"; curl -s $ISS/.well-known/oauth-authorization-server; echo;;
  calls)
    A=$(token alice "catalog:read orders:write" $URL); claims $A
    printf "alice get_stock: "; call $A get_stock $ROSE
    printf "alice update_stock: "; call $A update_stock "$STOCK" 2
    printf "alice, Mcp-Name get_stock: "; call $A update_stock "$STOCK" 3 "" get_stock
    O=$(token alice orders:write $URL); printf "orders:write only, tools/list: "; call $O "" "" 4
    W=$(token alice catalog:read http://127.0.0.1:8766/mcp); printf "token for 8766: "; call $W get_stock $ROSE 5
    S=$(token sam "catalog:read stock:write" $URL); printf "sam update_stock: "; call $S update_stock "$STOCK" 6;;
  state)  # place_order's two rounds (chapter 7), each round with its own token
    A=$(token alice "catalog:read orders:write" $URL); S=$(token sam "catalog:read orders:write" $URL)
    ORDER='{"sku":"LAV-HID","store":"Millbeck","quantity":1,"customer":"alice","order_key":"AL-7"}'
    STATE=$(CUT=99999 call $A place_order $ORDER | sed -n 's/.*"requestState":"\([^"]*\)".*/\1/p')
    echo "round 1, alice's token: input_required, requestState ${STATE%%.*}.(sealed, not shown)"
    R='"inputResponses":{"brackenfold.orders:ask_to_confirm":{"action":"accept","content":'\
'{"deliver_on":"2027-03-01"}}},"requestState":"'$STATE'",'
    printf "round 2, sam's token: "; call $S place_order $ORDER 2 "$R"
    printf "round 2, alice's token: "; call $A place_order $ORDER 3 "$R";;
  wrong-mount) printf "alice update_stock: "; call $(token alice "catalog:read orders:write" $URL) update_stock "$STOCK";;
  alice|sam) HIDE="/mcp HTTP\|oauth-protected-resource"  # the issuer's log, not the server's access lines
    uv run python -m ch10.host $CASE 1;;  # one run: every HTTP request the host makes
  ask) uv run python -m ch10.host alice 3; uv run python -m ch10.host sam 3;;
esac
logs
