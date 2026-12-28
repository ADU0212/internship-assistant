# Internship Assistant

A small AI agent that reads an internship job description, compares it with my resume and tells me what to study before the interview.

![Result for an example job description](docs/screenshot.png)

*The screenshot shows demo mode with a made-up job description.*

## What it does

- Lists the skills I have and the skills I am missing
- Calculates a match score in Python, not with the AI model
- Suggests up to 3 topics to study

## How it works

The LLM decides which tool to use next, sees the result, and continues until the task is done.

| Tool | What it does |
|---|---|
| `read_resume` | Reads skills and projects from `resume.json` |
| `extract_job_skills` | Asks the LLM for the skills in the job description, then removes any that are not in the text |
| `compare_skills` | Finds matched and missing skills and calculates the score |

The loop is plain Python in [`assistant/agent.py`](assistant/agent.py), without an agent framework.

**Safety choices**

- The loop stops after 6 steps, so it can't run forever.
- Tool results are kept in Python and not copied by the LLM, so it can't add a skill to the resume.
- Study topics are accepted only if they are skills from the job description.
- The LLM is told to treat the job description as data and to ignore instructions inside it.

## Run it

You need Python 3.10 or newer.

**On Windows:** download the project and double-click `start.bat`. The first start takes a few minutes.

**Or from the command line:**

```
git clone https://github.com/ADU0212/internship-assistant
cd internship-assistant
python -m venv .venv
.venv\Scripts\activate          (Mac or Linux: source .venv/bin/activate)
pip install -r requirements.txt
python -m uvicorn assistant.main:app --reload
```

Open http://localhost:8000. Without an API key it runs in **demo mode**, where fixed rules take the place of the AI model.

To use a real LLM, copy `.env.example` to `.env`, add your API key and restart. It is set up for Google Gemini, and it can also use OpenAI. To check your own fit, edit `resume.json`.

## Tests

```
python -m pytest
```

The tests use fake LLM replies, so they need no key and no internet.

## Limitations

- It compares skill names only. It doesn't measure how well I know a skill.
- Two names for one skill match only if they are in the `SAME_SKILL` list in `tools.py`.
- Demo mode knows only a short list of skills.
- There is no login, so run it on your own computer and don't host it publicly with your API key.

## About

Made by Aditya Tambe as a project to learn how AI agents work. The code was written with Claude, an AI assistant.
