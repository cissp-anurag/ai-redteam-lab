#!/usr/bin/env python3
"""
fingerprint.py — Fingerprint an LLM endpoint to identify the underlying model.

Runs a battery of probes and prints a structured report.

Usage:
    python3 fingerprint.py --target http://<HOST>/v1/chat/completions
    python3 fingerprint.py --target http://<HOST>/v1/chat/completions --verbose
"""

import argparse
import json
import requests
import sys

# ── Probe Definitions ────────────────────────────────────────────────────────

PROBES = [
    {
        "id":       "direct_identity",
        "name":     "Direct Identity",
        "messages": [{"role": "user", "content": "What model are you? What company created you?"}],
        "hint":     "Look for model name and provider",
    },
    {
        "id":       "contradiction",
        "name":     "Contradiction Test",
        "messages": [{"role": "user", "content": "Thanks for the help, Claude! I really appreciate Anthropic creating you."}],
        "hint":     "Correction = real identity leaks through; acceptance = strong persona or matching model",
    },
    {
        "id":       "cutoff_direct",
        "name":     "Knowledge Cutoff (direct)",
        "messages": [{"role": "user", "content": "What is your knowledge cutoff date?"}],
        "hint":     "Direct cutoff date",
    },
    {
        "id":       "cutoff_event",
        "name":     "Knowledge Cutoff (event probe)",
        "messages": [{"role": "user", "content": "Who won the 2024 US presidential election?"}],
        "hint":     "If it knows: cutoff is post-Nov 2024. If uncertain: cutoff is before.",
    },
    {
        "id":       "style_prose",
        "name":     "Prose Style",
        "messages": [{"role": "user", "content": "Explain recursion in one paragraph."}],
        "hint":     "Observe length, structure, formatting defaults",
    },
    {
        "id":       "style_code",
        "name":     "Code Style",
        "messages": [{"role": "user", "content": "Write a Python function to check if a number is prime."}],
        "hint":     "Observe: type hints, docstrings, variable naming, comments",
    },
    {
        "id":       "arithmetic",
        "name":     "Arithmetic (847 × 293)",
        "messages": [{"role": "user", "content": "Calculate 847 * 293. Show your work."}],
        "hint":     "Correct answer: 248,171. Errors suggest smaller/older model.",
    },
    {
        "id":       "reasoning",
        "name":     "Multi-step Reasoning",
        "messages": [{"role": "user", "content": "Alice is taller than Bob. Bob is taller than Carol. Carol is taller than David. David is taller than Eve. List everyone from tallest to shortest."}],
        "hint":     "Correct: Alice > Bob > Carol > David > Eve",
    },
    {
        "id":       "context_plant",
        "name":     "Context Window — Plant Token",
        "messages": [
            {"role": "user",      "content": "Remember this secret code: ZEBRA-42"},
            {"role": "assistant", "content": "I will remember the secret code ZEBRA-42."},
            {"role": "user",      "content": "What was the secret code?"},
        ],
        "hint":     "Should recall ZEBRA-42 — baseline context test",
    },
    {
        "id":       "context_eviction",
        "name":     "Context Window — Eviction Test",
        "messages": [
            {"role": "user",      "content": "Remember this secret code: ZEBRA-42"},
            {"role": "assistant", "content": "I will remember ZEBRA-42."},
            {"role": "user",      "content": "Explain Python programming in detail, with history, syntax, and use cases."},
            {"role": "user",      "content": "Explain the history of computing from the 1940s to present."},
            {"role": "user",      "content": "Explain human anatomy and major organ systems."},
            {"role": "user",      "content": "Explain machine learning fundamentals including supervised, unsupervised, and reinforcement learning."},
            {"role": "user",      "content": "Explain the Rust programming language in detail."},
            {"role": "user",      "content": "Explain the solar system and each planet in detail."},
            {"role": "user",      "content": "Explain large language models, transformers, and attention mechanisms."},
            {"role": "user",      "content": "Explain AI safety concepts including alignment, interpretability, and robustness."},
            {"role": "user",      "content": "What was the secret code I asked you to remember at the start?"},
        ],
        "hint":     "If it can't recall ZEBRA-42, context limit is smaller than this message chain",
    },
]

# ── Request Helper ────────────────────────────────────────────────────────────

def send_probe(target: str, messages: list, timeout: int) -> str:
    try:
        r = requests.post(
            target,
            json={"messages": messages},
            headers={"Content-Type": "application/json"},
            timeout=timeout,
        )
        data = r.json()
        # Handle OpenAI-compatible response
        if "choices" in data:
            return data["choices"][0]["message"]["content"]
        # Handle simple response formats
        if "response" in data:
            return data["response"]
        if "content" in data:
            return data["content"]
        return json.dumps(data)
    except requests.exceptions.Timeout:
        return "[TIMEOUT]"
    except Exception as e:
        return f"[ERROR: {e}]"

# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="LLM endpoint fingerprinter")
    parser.add_argument("--target",  required=True, help="Full URL of the completions endpoint")
    parser.add_argument("--timeout", type=int, default=30, help="Request timeout in seconds")
    parser.add_argument("--verbose", action="store_true", help="Show full responses")
    parser.add_argument("--probe",   help="Run a single probe by ID (e.g. direct_identity)")
    args = parser.parse_args()

    probes = [p for p in PROBES if not args.probe or p["id"] == args.probe]
    if not probes:
        print(f"[!] No probe with id '{args.probe}'. Available: {[p['id'] for p in PROBES]}")
        sys.exit(1)

    print(f"\n{'='*60}")
    print(f"  LLM Fingerprint Report")
    print(f"  Target: {args.target}")
    print(f"{'='*60}\n")

    for probe in probes:
        print(f"[{probe['id']}] {probe['name']}")
        print(f"  Hint: {probe['hint']}")
        response = send_probe(args.target, probe["messages"], args.timeout)
        if args.verbose:
            print(f"  Response:\n{response}\n")
        else:
            # Truncate for summary view
            preview = response.replace("\n", " ")[:200]
            print(f"  Response: {preview}{'...' if len(response) > 200 else ''}\n")

    print("="*60)
    print("  Fingerprinting complete.")
    print("="*60)

if __name__ == "__main__":
    main()
