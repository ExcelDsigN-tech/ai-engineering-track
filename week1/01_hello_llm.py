"""Day 1: your first LLM call. Gemini free tier through its OpenAI-compatible API,
so the same openai SDK code works later with OpenAI, Claude-compatible gateways, etc."""
import os, sys
from dotenv import load_dotenv
from openai import OpenAI, APIStatusError, APITimeoutError, APIConnectionError

load_dotenv()
key = os.getenv("GEMINI_API_KEY")
if not key:
    sys.exit("No GEMINI_API_KEY. Copy .env.example to .env and paste your key from https://aistudio.google.com/apikey")

# Fail fast instead of silently retrying for minutes when Google is busy
client = OpenAI(base_url="https://generativelanguage.googleapis.com/v1beta/openai/", api_key=key, timeout=60, max_retries=1)
model = os.getenv("LLM_MODEL", "gemini-flash-lite-latest")

question = " ".join(sys.argv[1:]) or "In 3 bullet points, what does an AI engineer do day to day?"
try:
    resp = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "You are a concise senior engineer mentoring a junior developer."},
            {"role": "user", "content": question},
        ],
        temperature=0.3,
    )
except (APIStatusError, APITimeoutError, APIConnectionError) as e:
    code = getattr(e, "status_code", None)
    hint = {503: "Google's servers are busy. Wait a minute, or set LLM_MODEL to another model in .env.",
            429: "Free-tier limit reached. Wait a minute (or until tomorrow for the daily limit).",
            404: "That model name isn't available. Change LLM_MODEL in .env.",
            400: "Check the key in .env: one key, no spaces or quotes.",
            401: "The key was rejected. Make a new one at https://aistudio.google.com/apikey"}.get(code, "Check your internet connection and try again.")
    sys.exit(f"Request failed ({code or type(e).__name__}) using {model}. {hint}")
print(resp.choices[0].message.content)
if resp.usage:
    print(f"\n[{model} · tokens: {resp.usage.prompt_tokens} in, {resp.usage.completion_tokens} out]")
