#!/bin/sh
# The claude command line of the tests, which answers from a script. It says the stream of the real one: each block
# streams in parts and settles whole, and the result says the usage and the running cost. It writes, beside itself,
# the words of each process it was, the id of each, each line of input it read, and how many turns it answered in
# all. The word of a turn is the JSON text in the file word.N beside it, for the Nth turn of all, and else a close of
# "reply n", for the nth turn of its process. A line that holds FAIL ends it with a failure, a line that holds WAIT
# gets no answer, a line that holds LONG gets a line longer than a reader takes, a line that holds ERROR gets a result
# that says an error, a line that holds LIMIT gets, once, a result that says the usage limit ends a second from now, a line that holds BARE gets a result with no block before it, a line that holds DEEP gets a long signed thought, a signed thought with no text and a redacted thought before its text, a line that holds THINK gets a
# thought before the text, a line that holds PONDER gets a thought that never ends, and a line that holds LOUD closes the stdout, writes more on the stderr than its pipe holds,
# and ends it with a failure, and a line that holds GAP streams its text with its first part left out, and settles the
# text whole. A line that holds LOOP gets a message that calls a tool before the last one, as a turn of many
# requests does, and a result whose usage is the sum of the two. A line that holds MUTE closes the stdout and lives
# on, and a line that holds ORPHAN starts a process that
# holds the stdout and the stderr open, writes the id of that process in the file orphan beside it, says so on the
# stderr, and ends it with a failure. When the file loud stands beside it, it writes more on the stderr than its pipe
# holds before it reads any input, when the file odd stands beside it, it writes a line that is no JSON before it reads
# any input, and when the file deaf stands beside it, it reads no input and lives on. When the file events stands
# beside it, it writes its lines before its answer to each line of input. When the file cost stands beside
# it, each turn costs the dollars that it holds, when the file usage stands beside it, each request says the
# usage that it holds, and when the file thought stands beside it, a line that holds THINK thinks the text that it
# holds, which no quote and no backslash may hold, and when the file signature stands beside it, signs that thought with
# its text. When the file start stands beside it, the start of each message says the usage that it holds. It writes the
# MAX_THINKING_TOKENS of each process beside it too, or unset. It writes the
# CLAUDE_CODE_OAUTH_TOKEN and the CLAUDE_CONFIG_DIR of each process beside it too, in token.N and
# configdir.N, or unset. When the file limited.TOKEN stands beside it, each turn of a process whose token is TOKEN gets
# a result that says the usage limit ends in as many seconds as the file holds, when the file told.TOKEN
# stands beside it, each turn of such a process gets its lines before its answer, as the limits that the
# real one tells, and when the file signedout.TOKEN
# stands beside it, a result that says the account is signed out. When the file lost stands beside it, a process
# that resumes a conversation says on the stderr that it holds no such conversation and ends with a failure before it
# reads any input, as many times as the file holds, or once when it holds nothing. It lists the flag
# --system-prompt-snapshot in its help, unless the file nosnapshot stands beside it, and it writes the
# CLAUDE_CODE_DISABLE_CLAUDE_MDS of each process beside it too, in mds.N, or unset, its
# CLAUDE_CODE_DISABLE_ENVIRONMENT_INFO in place.N, or unset, and its CLAUDE_CODE_PROMPT_CACHE_TTL,
# CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL and CLAUDE_CODE_MESSAGES_PROMPT_CACHE_TTL, each or unset, in ttl.N.
here=$(dirname "$0")
# When the FIFO lifeline stands beside it, each process holds its end for writing until it ends, so the reader knows
# when no process of it lives.
if [ -p "$here/lifeline" ]; then exec 9>>"$here/lifeline"; fi
# When the file orphan stands beside it, it starts a process in the background that holds the lifeline, reads no stdin
# and outlives it, as a tool of the real command line may.
if [ -f "$here/orphan" ]; then sleep 600 </dev/null >/dev/null 2>&1 & fi
# A process that furb starts to ask for the models (FURB_CLAUDE_DISCOVER) answers control requests and no turn, and
# leaves no trace of a process of a turn. It writes a line in discoveries for each one. When the file models stands
# beside it, each of its lines is an alias, its window and its efforts joined by commas, or - for none, and it
# answers from them; else it answers each request with an error, as a command line that has no discovery does.
# When the file offline stands too, a process that has CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC set answers initialize
# with its content, as the real command line lists other models with its traffic off. While the file slow stands
# beside it, it answers no request.
if [ -n "${FURB_CLAUDE_DISCOVER-}" ]; then
  echo "$$" >> "$here/discoveries"
  while [ -f "$here/slow" ]; do sleep 0.05; done
  while IFS= read -r line; do
    id=$(printf '%s' "$line" | sed 's/.*"request_id":"\([^"]*\)".*/\1/')
    body=
    if [ -f "$here/models" ]; then
      case $line in
        *'"initialize"'*)
          if [ -n "${CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC-}" ] && [ -f "$here/offline" ]; then body=$(cat "$here/offline"); else
          list=$(awk '{n = split($3, e, ","); l = ""; if ($3 != "-") for (i = 1; i <= n; i++) l = l (i > 1 ? "," : "") "\"" e[i] "\""; printf "%s{\"value\":\"%s\",\"supportsEffort\":%s,\"supportedEffortLevels\":[%s]}", (NR > 1 ? "," : ""), $1, ($3 == "-" ? "false" : "true"), l}' "$here/models")
          body="{\"models\":[{\"value\":\"default\",\"supportsEffort\":true},$list]}"; fi ;;
        *set_model*) printf '%s' "$line" | sed 's/.*"model":"\([^"]*\)".*/\1/' > "$here/model"; body='{}' ;;
        *get_context_usage*)
          body=$(awk -v m="$(cat "$here/model")" '$1 == m {printf "{\"maxTokens\":%s,\"model\":\"resolved-%s\"}", $2, m}' "$here/models") ;;
      esac
    fi
    if [ -n "$body" ]; then
      printf '%s\n' "{\"type\":\"control_response\",\"response\":{\"subtype\":\"success\",\"request_id\":\"$id\",\"response\":$body}}"
    else
      printf '%s\n' "{\"type\":\"control_response\",\"response\":{\"subtype\":\"error\",\"request_id\":\"$id\",\"error\":\"unsupported\"}}"
    fi
  done
  exit 0
fi
for arg in "$@"; do
  if [ "$arg" = --help ]; then
    echo "Usage: claude [options]"
    echo "  --system-prompt <prompt>  System prompt to use for the session"
    [ -f "$here/nosnapshot" ] || echo "  --system-prompt-snapshot <on|off>  Record the system prompt once per conversation"
    exit 0
  fi
done
printf '%s\0' "$@" > "$here/args.$$"
printf '%s' "${CLAUDE_CODE_DISABLE_CLAUDE_MDS-unset}" > "$here/mds.$$"
printf '%s' "${CLAUDE_CODE_DISABLE_ENVIRONMENT_INFO-unset}" > "$here/place.$$"
printf '%s %s %s' "${CLAUDE_CODE_PROMPT_CACHE_TTL-unset}" "${CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL-unset}" \
  "${CLAUDE_CODE_MESSAGES_PROMPT_CACHE_TTL-unset}" > "$here/ttl.$$"
printf '%s' "${MAX_THINKING_TOKENS-unset}" > "$here/thinking.$$"
who=${CLAUDE_CODE_OAUTH_TOKEN-unset}
printf '%s' "$who" > "$here/token.$$"
printf '%s' "${CLAUDE_CONFIG_DIR-unset}" > "$here/configdir.$$"
if [ -f "$here/deaf" ]; then echo "$$" >> "$here/pids"; exec sleep 60; fi
echo "$$" >> "$here/pids"
id=none
resumed=
last=
for arg in "$@"; do
  case $last in --session-id|--resume) id=$arg ;; esac
  if [ "$last" = --resume ]; then resumed=1; fi
  if [ "$arg" = --fork-session ]; then id="$id-forked"; fi
  last=$arg
done
say() { printf '%s\n' "{\"type\":\"stream_event\",\"event\":$1}"; }
settle() { printf '%s\n' "{\"type\":\"assistant\",\"message\":{\"content\":[$1]${2:+,\"usage\":$2}}}"; }
part() { say "{\"type\":\"content_block_delta\",\"index\":$at,\"delta\":{\"type\":\"text_delta\",\"text\":$1}}"; }
if [ -f "$here/loud" ]; then head -c 262144 /dev/zero | tr '\0' e >&2; fi
if [ -f "$here/odd" ]; then echo "no line of json"; fi
if [ -f "$here/lost" ] && [ -n "$resumed" ]; then
  left=$(cat "$here/lost")
  if [ "${left:-1}" -le 1 ]; then rm -f "$here/lost"; else echo $((left - 1)) > "$here/lost"; fi
  echo "No conversation found with session ID: $id" >&2
  exit 1
fi
n=0
while IFS= read -r line; do
  printf '%s\n' "$line" >> "$here/in"
  if [ -f "$here/events" ]; then cat "$here/events"; fi
  if [ -f "$here/told.$who" ]; then cat "$here/told.$who"; fi
  if [ -f "$here/limited.$who" ]; then
    echo "{\"type\":\"result\",\"is_error\":true,\"result\":\"Claude AI usage limit reached|$(( $(date +%s) + $(cat "$here/limited.$who") ))\"}"
    continue
  fi
  if [ -f "$here/signedout.$who" ]; then
    echo '{"type":"result","is_error":true,"result":"Invalid API key · Please run /login"}'
    continue
  fi
  case $line in
    *FAIL*) echo "deliberate failure" >&2; exit 2 ;;
    *WAIT*) continue ;;
    # A line that holds PONDER gets a thought that never ends, so its model only thinks, and it
    # takes no turn of the count, as WAIT.
    *PONDER*)
      say '{"type":"message_start"}'
      say '{"type":"content_block_start","index":0,"content_block":{"type":"thinking","thinking":""}}'
      say '{"type":"content_block_delta","index":0,"delta":{"type":"thinking_delta","thinking":"The boot reads the record.\nThen it stands the image of the life."}}'
      continue ;;
    # A line that holds UNSAFE gets a message that a safety check stopped, as the API streams its end.
    *UNSAFE*)
      say '{"type":"message_start"}'
      say '{"type":"content_block_start","index":0,"content_block":{"type":"text","text":"x = 1"}}'
      say '{"type":"content_block_stop","index":0}'
      say '{"type":"message_delta","delta":{"stop_reason":"refusal","stop_details":{"type":"refusal","category":"cyber"}},"usage":{"output_tokens":3}}'
      echo '{"type":"result","total_cost_usd":0.01,"usage":{}}'
      continue ;;
    *LOUD*) exec 1>&-; head -c 262144 /dev/zero | tr '\0' e >&2; exit 3 ;;
    *MUTE*) exec 1>&-; exec sleep 60 ;;
    *ORPHAN*) sleep 60 & echo $! > "$here/orphan"; echo "orphan left" >&2; exit 4 ;;
    *LONG*) head -c 33554433 /dev/zero; echo; continue ;;
    *ERROR*) echo '{"type":"result","is_error":true,"result":"the model is overloaded"}'; continue ;;
    *DETAIL*) echo '{"type":"result","subtype":"error_during_execution","is_error":true,"result":"","api_error_status":401,"errors":["Invalid API key","Please run /login"]}'; continue ;;
    *LIMIT*)
      if [ ! -f "$here/limited" ]; then
        touch "$here/limited"
        echo "{\"type\":\"result\",\"is_error\":true,\"result\":\"Claude AI usage limit reached|$(( $(date +%s) + 1 ))\"}"
        continue
      fi ;;
    *BARE*) echo '{"type":"result","result":"close(1)","usage":{}}'; continue ;;
    # While the file hold stands beside it, a line that holds HOLD gets no answer, and when hold holds stream, the
    # first part of a text
    # before the silence, after a start of its message that names its model and says what it read. It says held and its id on the lifeline then.
    *HOLD*)
      if [ -f "$here/hold" ]; then
        if [ "$(cat "$here/hold")" = stream ]; then
          at=0
          say '{"type":"message_start","message":{"model":"claude-sonnet-5-5","usage":{"input_tokens":1000,"output_tokens":0,"cache_read_input_tokens":0,"cache_creation_input_tokens":2000}}}'
          say '{"type":"content_block_start","index":0,"content_block":{"type":"text","text":""}}'
          part '"close("'
        fi
        if [ -p "$here/lifeline" ]; then echo "held $$" >&9; fi
        continue
      fi ;;
  esac
  n=$((n + 1))
  count=$(( $(cat "$here/count" 2>/dev/null || echo 0) + 1 ))
  echo "$count" > "$here/count"
  spent='{"input_tokens":10,"output_tokens":5,"cache_read_input_tokens":20,"cache_creation_input_tokens":3}'
  if [ -f "$here/usage" ]; then spent=$(cat "$here/usage"); fi
  used=$spent
  case $line in
    *LOOP*)
      say '{"type":"message_start"}'
      settle '{"type":"tool_use","id":"t1","name":"Bash","input":{}}' '{"input_tokens":1000,"output_tokens":900,"cache_read_input_tokens":2000,"cache_creation_input_tokens":0}'
      used='{"input_tokens":1010,"output_tokens":905,"cache_read_input_tokens":2020,"cache_creation_input_tokens":3}' ;;
    # A line that holds HEALED gets, before its message, the note that the real command line says when it took an image
    # that the API refused out of the conversation and asks again.
    *HEALED*)
      echo '{"type":"assistant","message":{"model":"<synthetic>","content":[{"type":"text","text":"API Error: an image in the conversation could not be processed and was removed."}],"usage":{"input_tokens":0,"output_tokens":0}},"error":"invalid_request","api_error":"media_removed"}' ;;
  esac
  begun=
  if [ -f "$here/start" ]; then begun=",\"usage\":$(cat "$here/start")"; fi
  say "{\"type\":\"message_start\",\"message\":{\"model\":\"claude-sonnet-5-5\"$begun}}"
  at=0
  case $line in
    *THINK*)
      thought=hmm
      if [ -f "$here/thought" ]; then thought=$(cat "$here/thought"); fi
      sign=sig
      if [ -f "$here/signature" ]; then sign=$(cat "$here/signature"); fi
      say '{"type":"content_block_start","index":0,"content_block":{"type":"thinking","thinking":""}}'
      say "{\"type\":\"content_block_delta\",\"index\":0,\"delta\":{\"type\":\"thinking_delta\",\"thinking\":\"$thought\"}}"
      say "{\"type\":\"content_block_delta\",\"index\":0,\"delta\":{\"type\":\"signature_delta\",\"signature\":\"$sign\"}}"
      say '{"type":"content_block_stop","index":0}'
      settle "{\"type\":\"thinking\",\"thinking\":\"$thought\",\"signature\":\"$sign\"}"
      at=1 ;;
    # A line that holds DEEP gets a long signed thought in parts, a signed thought whose display the
    # API omitted, with no text, as the real command line gives one, then a thought that the API
    # redacted, before its word.
    *DEEP*)
      say '{"type":"content_block_start","index":0,"content_block":{"type":"thinking","thinking":""}}'
      thought=$(awk 'BEGIN { for (i = 1; i <= 4000; i++) printf "step %d of a long thought. ", i }')
      { printf '%s' "$thought" | fold -w 20000; echo; } | while IFS= read -r piece; do
        say "{\"type\":\"content_block_delta\",\"index\":0,\"delta\":{\"type\":\"thinking_delta\",\"thinking\":\"$piece\"}}"
      done
      sign=$(awk 'BEGIN { for (i = 1; i <= 512; i++) printf "%x", i % 16 }')
      say "{\"type\":\"content_block_delta\",\"index\":0,\"delta\":{\"type\":\"signature_delta\",\"signature\":\"$sign\"}}"
      say '{"type":"content_block_stop","index":0}'
      say '{"type":"content_block_start","index":1,"content_block":{"type":"thinking","thinking":""}}'
      say "{\"type\":\"content_block_delta\",\"index\":1,\"delta\":{\"type\":\"signature_delta\",\"signature\":\"omitted-$sign\"}}"
      say '{"type":"content_block_stop","index":1}'
      say '{"type":"content_block_start","index":2,"content_block":{"type":"redacted_thinking","data":"opaque"}}'
      say '{"type":"content_block_stop","index":2}'
      settle "{\"type\":\"thinking\",\"thinking\":\"$thought\",\"signature\":\"$sign\"},{\"type\":\"thinking\",\"thinking\":\"\",\"signature\":\"omitted-$sign\"},{\"type\":\"redacted_thinking\",\"data\":\"opaque\"}"
      at=3 ;;
    # A line that holds REDACT gets a thought that the API redacted before its word.
    *REDACT*)
      say '{"type":"content_block_start","index":0,"content_block":{"type":"redacted_thinking","data":"opaque"}}'
      say '{"type":"content_block_stop","index":0}'
      settle '{"type":"redacted_thinking","data":"opaque"}'
      at=1 ;;
  esac
  say "{\"type\":\"content_block_start\",\"index\":$at,\"content_block\":{\"type\":\"text\",\"text\":\"\"}}"
  if [ -f "$here/word.$count" ]; then
    word=$(cat "$here/word.$count")
    part "$word"
  else
    # A turn that holds an image says so in its reply, so the model is seen to get it.
    seen="reply $n"
    case $line in *'"type":"image"'*) seen="an image, reply $n" ;; esac
    word="\"close(\\\"$seen\\\")\""
    case $line in *GAP*) ;; *) part '"close("' ;; esac
    part "\"\\\"$seen\\\")\""
  fi
  say "{\"type\":\"content_block_stop\",\"index\":$at}"
  # As the real command line, the message settles with the usage of its start, which counts one
  # token out, and the delta at its end says what it spent in all.
  settle "{\"type\":\"text\",\"text\":$word}" "{\"input_tokens\":10,\"output_tokens\":1,\"cache_read_input_tokens\":20,\"cache_creation_input_tokens\":3}"
  say "{\"type\":\"message_delta\",\"delta\":{\"stop_reason\":\"end_turn\"},\"usage\":$spent}"
  # A line that holds LATE gets a message settled again after its delta, with the usage of its start.
  case $line in *LATE*) settle "{\"type\":\"text\",\"text\":$word}" "{\"input_tokens\":10,\"output_tokens\":1,\"cache_read_input_tokens\":20,\"cache_creation_input_tokens\":3}" ;; esac
  say '{"type":"message_stop"}'
  paid="0.0$n"
  if [ -f "$here/cost" ]; then paid=$(awk "BEGIN { print $n * $(cat "$here/cost") }"); fi
  printf '%s\n' "{\"type\":\"result\",\"session_id\":\"$id\",\"total_cost_usd\":$paid,\"usage\":$used}"
done
