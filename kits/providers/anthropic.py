"""Claude by a key, in the form Messages of Anthropic: there a past stays in the cache, and what the model thought goes back to it. The key, the address and the models are those of openai.py."""
import json, urllib.request
from common import Fault, refusal, stream
from openai import accounts, login, looks, models, refuses, tends, where

KEEPS = 300
MARK = {"cache_control": {"type": "ephemeral"}}  # for 5 minutes: an hour costs 2 times the input at each write, and this 1.25 times


def begin(t):
  (url, key), t.hears, said = where(t.account, t.settings), None, []
  for n, (words, read) in enumerate(t.turns):
    if words: said.append({"role": "assistant", "content": [*t.before(n).get("thought", []), {"type": "text", "text": words}]})
    said.append({"role": "user", "content": [{"type": "text", "text": one} if isinstance(one, str) else {"type": "image", "source": {"type": "base64", "media_type": "image/" + one[0], "data": one[1]}} for one in t.pieces(read)]})
  heard = [one["content"] for one in said if one["role"] == "user"]
  for turn, at in t.marks(): heard[turn - len(t.turns)][at].update(MARK)
  if said[0]["role"] == "assistant": said.insert(0, {"role": "user", "content": "#start"})
  body = {"model": t.name, "max_tokens": 64000, "stream": True, "system": [dict({"type": "text", "text": t.system}, **MARK)], "messages": said}
  if t.effort and "effort" not in t.way.without: body["output_config"] = {"effort": t.effort}
  if t.effort and "thought" not in t.way.without: body["thinking"] = {"type": "adaptive"}  # Claude 5 and later do so by themselves
  yield from stream(t, urllib.request.Request(url + "/messages", json.dumps(body).encode(), {"Content-Type": "application/json", "User-Agent": "furb", "Authorization": "Bearer " + key, "anthropic-version": "2026-10-21"}))


def hear(t, event):
  kind, delta = event["type"], event.get("delta") or {}
  if kind == "error": raise refusal(500, json.dumps(event))
  if kind == "message_start": yield "used", dict(counted(event["message"]), model=event["message"]["model"])
  elif kind == "content_block_start":
    t.block = event["content_block"]
    if "thinking" in t.block["type"]: yield "thinks", ""
  elif kind == "content_block_delta" and delta["type"] == "text_delta": yield "text", delta["text"]
  elif kind == "content_block_delta":
    for word in {"thinking", "signature"} & {*delta}: t.block[word] = (t.block.get(word) or "") + delta[word]
    if delta.get("thinking"): yield "thinks", delta["thinking"]
  elif kind == "content_block_stop" and "thinking" in t.block["type"]: yield "thought", t.block
  elif kind == "message_delta":
    yield "used", counted(event)
    why = delta.get("stop_reason")
    if why == "max_tokens": raise Fault("too much", "it was longer than the model may write")
    if why not in ("end_turn", "stop_sequence"): raise Fault("refused", "Claude stopped it (%s), and would stop the same words again" % why)
    yield "end", None


def counted(event):
  words = {"read": "cache_read_input_tokens", "written": "cache_creation_input_tokens", "new": "input_tokens", "out": "output_tokens"}
  return {word: event["usage"][key] for word, key in words.items() if event["usage"].get(key)}
