# AI Engineering Track

My 12-week plan to become an AI engineer (builder route), 2 hours a day.

- **Tracker (daily check-ins, attendance, progress):** https://claude.ai/artifact/66X2ux6AhhSip5ioXV24nH
- **Main course:** https://github.com/microsoft/generative-ai-for-beginners (weeks 1–6)
- **Agents course:** https://github.com/microsoft/ai-agents-for-beginners (weeks 7–9)
- **Reference only:** https://github.com/microsoft/AI-For-Beginners (lessons 3–5, 14, 18–20)

Note: the Microsoft course lessons often use GitHub Models, which GitHub shut down on 30 July 2026.
Use the Gemini client setup from `week1/01_hello_llm.py` in place of theirs. It's the same openai SDK.

## Setup (once)

```bash
cd ~/Documents/ai-engineering-track
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
cp .env.example .env   # then paste your key from https://aistudio.google.com/apikey
.venv/bin/python week1/01_hello_llm.py
```

## Week 1: setup and first API calls (2 h/day)

| Day | Do | Done when |
|---|---|---|
| 1 | Get your Gemini key, run `01_hello_llm.py`, ask it 5 of your own questions | You see a model answer in your terminal |
| 2 | GenAI lessons 00–01 (read the README, skip their setup, use yours) | You can explain tokens, prompts and temperature in your own words |
| 3 | GenAI lesson 02 (comparing LLMs) + lesson 04 (prompt fundamentals) | You've tried 3 prompt styles on the same question |
| 4 | Write `week1/02_structured.py` (instructions inside the file) | Receipt text in, valid JSON out |
| 5 | Make `02_structured.py` reliable: test 3 real receipts or invoices, check totals add up | All 3 parse correctly |
| 6 | `git init`, push this folder to a public GitHub repo with a short README | There's a repo URL |
| 7 | Weekly review: 5 lines in the tracker. Did I ship? Did I earn? | Check-in saved |

Log every session in the tracker, even a bad one. A 20-minute day still counts toward the streak.
