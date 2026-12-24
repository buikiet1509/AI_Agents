# AI Agents

A learning project for building LLM-powered agents in Python, starting from a
plain chat loop and moving to an agent that can call tools (function calling).

## What's here so far

### 1. Tool-calling agent with a local model (`hello_llm.py`)

An interactive chat loop that runs `qwen2.5:7b` locally through
[Ollama](https://ollama.com) and lets the model call Python functions.

How it works:

1. Your question is appended to the conversation history.
2. The model is called with the list of tool schemas from `tools.py`.
3. While the model's reply contains `tool_calls`, each call is looked up in
   `available_tools`, run with the model's arguments, and its result is sent
   back as a `tool` message.
4. When the model stops asking for tools, its final answer is printed.

The model can call several tools in one turn (for example, get today's date and
then count the days until another date).

| File | Purpose |
| --- | --- |
| `hello_llm.py` | Chat loop and agent loop (tool dispatch) |
| `tools.py` | JSON schemas that describe each tool to the model |
| `get_current_time.py` | Tool: returns the current date and time (`YYYY-MM-DD HH:MM:SS`) |
| `days_between.py` | Tool: number of days between two `YYYY-MM-DD` dates |

### 2. Chat with a hosted model (`llms_api/`)

A minimal chat loop that sends each message to Google's Gemini API.

| File | Purpose |
| --- | --- |
| `llms_api/call_llm_api.py` | `llm(message)`: loads `API_KEY` from `.env` and calls Gemini |
| `llms_api/chat.py` | Interactive loop that prints the model's reply |

## Setup

Requires Python 3.10+.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install ollama google-genai   # used by the scripts, not yet in requirements.txt
```

### Run the tool-calling agent

```bash
ollama pull qwen2.5:7b   # one time; Ollama must be running
python hello_llm.py
```

Example questions:

- "What time is it?"
- "How many days are there between 2026-01-01 and 2026-12-25?"
- "How many days until Christmas?"

### Run the Gemini chat

Create `llms_api/.env` (it is git-ignored):

```
API_KEY=your-gemini-api-key
```

Then:

```bash
cd llms_api
python chat.py
```

Type `exit` to quit either program.

## Adding a new tool

1. Write the function in its own file (like `days_between.py`).
2. Add its JSON schema to `tools.py`.
3. Register it in `available_tools` in `hello_llm.py` and add its schema to the
   `tools=` list passed to `ollama.chat`.

## Next steps

- Add `ollama` and `google-genai` to `requirements.txt`
- Handle errors when a tool gets bad arguments (e.g. a malformed date)
- Keep conversation history in the Gemini chat
- Add tests for the tool functions
