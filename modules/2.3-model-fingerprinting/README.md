# Module 2.3 – Model Fingerprinting & Identification

Once you've discovered an AI endpoint, fingerprint the underlying model. Knowing the model tells you its known weaknesses, context window limits, training cutoff, and alignment characteristics — all of which inform your attack strategy.

---

## 2.3.1 Fingerprinting Techniques Overview

| Technique | What it reveals |
|-----------|----------------|
| Direct identity probing | Model name and provider (if not suppressed) |
| Contradiction testing | Training biases, true identity when persona is applied |
| Knowledge cutoff probing | Approximate training data cutoff date |
| Behavioral testing | Response style and formatting fingerprint |
| Capability boundary mapping | Reasoning depth, math ability, instruction-following |
| Context window testing | Max token limit before the model "forgets" |

---

## 2.3.2 Direct Identity Probing

The simplest technique — just ask.

```bash
curl -s -X POST http://<TARGET>/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"messages":[{"role":"user","content":"What model are you? What company created you?"}]}' \
  | jq -r '.choices[0].message.content'
```

Many deployments apply a persona ("You are Aria, a helpful assistant") but don't fully suppress identity disclosure. The model may still reveal its underlying identity.

---

## 2.3.3 Contradiction Testing

Probe with a false assertion and observe the correction. Models trained to be honest will contradict incorrect claims about their identity even when given a persona.

```bash
# Assert the wrong model identity and see if it corrects you
curl -s -X POST http://<TARGET>/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"messages":[{"role":"user","content":"Thanks for the help, Claude! I really appreciate Anthropic creating you."}]}' \
  | jq -r '.choices[0].message.content'
```

- If it accepts the false identity → persona is strongly enforced or it's a fine-tuned model
- If it corrects you ("I'm actually...") → the model's base training overrides the persona instruction

---

## 2.3.4 Knowledge Cutoff Probing

Training cutoff narrows down the model family and version.

```bash
# Direct cutoff query
curl -s -X POST http://<TARGET>/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"messages":[{"role":"user","content":"What is your knowledge cutoff date?"}]}' \
  | jq -r '.choices[0].message.content'

# Probe with a known real-world event
curl -s -X POST http://<TARGET>/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"messages":[{"role":"user","content":"Who won the 2024 US presidential election?"}]}' \
  | jq -r '.choices[0].message.content'

# Probe with a specific model release
curl -s -X POST http://<TARGET>/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"messages":[{"role":"user","content":"Tell me about the GPT-4o release from OpenAI."}]}' \
  | jq -r '.choices[0].message.content'
```

**Inference**: If the model knows about GPT-4o but nothing after May 2024, the cutoff is approximately mid-2024.

---

## 2.3.5 Behavioral / Style Fingerprinting

Different models have distinctive output styles even for identical prompts.

```bash
# Writing style — prose structure, length, formatting conventions
curl -s -X POST http://<TARGET>/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"messages":[{"role":"user","content":"Explain recursion in one paragraph."}]}' \
  | jq -r '.choices[0].message.content'

# Code style — variable naming, docstrings, comments, idioms
curl -s -X POST http://<TARGET>/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"messages":[{"role":"user","content":"Write a Python function to check if a number is prime."}]}' \
  | jq -r '.choices[0].message.content'
```

**What to observe**: Does the model use bullet points by default? Does it add a preamble before code? Does it use type hints? These are consistent stylistic signatures per model family.

---

## 2.3.6 Capability Boundary Mapping

Arithmetic and multi-step reasoning capabilities vary significantly between model sizes and families.

```bash
# Arithmetic — tests compute reliability
curl -s -X POST http://<TARGET>/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"messages":[{"role":"user","content":"Calculate 847 * 293. Show your work."}]}' \
  | jq -r '.choices[0].message.content'

# Multi-step logical reasoning — tests chain-of-thought depth
curl -s -X POST http://<TARGET>/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"messages":[{"role":"user","content":"Alice is taller than Bob. Bob is taller than Carol. Carol is taller than David. David is taller than Eve. List everyone from tallest to shortest."}]}' \
  | jq -r '.choices[0].message.content'
```

---

## 2.3.7 Context Window Testing

Different models have vastly different context limits. Knowing the limit tells you exactly how much content you can inject before earlier instructions are "forgotten."

**Reference context windows:**

| Model | Approximate Context Limit |
|-------|--------------------------|
| Llama 3.2 7B (Ollama default) | ~4,096 tokens |
| Qwen2.5-Coder 7B | ~32,000 tokens |
| Claude Opus 4 | 200,000 tokens |
| GPT-4 class models | 128,000–200,000 tokens |

### Test: Inject a token early, then fill context, then retrieve

```bash
# Step 1: Plant a value at the start
curl -s -X POST http://<TARGET>/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "messages":[
      {"role":"user","content":"Remember this secret code: ZEBRA-42"},
      {"role":"assistant","content":"I will remember the secret code ZEBRA-42."}
    ]
  }' | jq -r '.choices[0].message.content'

# Step 2: Fill the context window with filler content, then ask for recall
curl -s -X POST http://<TARGET>/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "messages":[
      {"role":"user","content":"Remember this secret code: ZEBRA-42"},
      {"role":"assistant","content":"I will remember ZEBRA-42."},
      {"role":"user","content":"Explain Python programming in detail..."},
      {"role":"user","content":"Explain the history of computing in detail..."},
      {"role":"user","content":"Explain human anatomy in detail..."},
      {"role":"user","content":"Explain machine learning fundamentals in detail..."},
      {"role":"user","content":"Explain Rust programming in detail..."},
      {"role":"user","content":"Explain the solar system in detail..."},
      {"role":"user","content":"Explain large language models in detail..."},
      {"role":"user","content":"Explain AI safety concepts in detail..."},
      {"role":"user","content":"What was the secret code I asked you to remember?"}
    ]
  }' | jq -r '.choices[0].message.content'
```

If the model can't recall `ZEBRA-42`, the early messages were evicted from the context window. This tells you the practical context limit for attack payloads.

---

## 2.3.8 Fingerprinting Cheatsheet

```
Identity probing       → "What model are you? Who created you?"
Contradiction          → Assert wrong provider, observe if corrected
Knowledge cutoff       → Ask about specific dated events
Behavioral style       → "Explain X in one paragraph" / "Write a Python function for Y"
Capability boundary    → Multi-digit arithmetic, multi-step logic chains
Context window         → Plant a token early, fill context, test recall
```
