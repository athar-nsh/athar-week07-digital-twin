# Digital Twin Agent - Week 7, Agent Foundations

ITI Athar, Week 7 task. An agent loop written by hand with no framework, used to build a digital twin: a chat page that answers questions about my work from a short bio.

**Live page:** https://nsh-26--noha-digital-twin.us-east.modal.run (the first visit can take about 15 seconds while the server starts)

**Hugging Face page:** https://huggingface.co/spaces/neural-lab-26/digital-twin (a static Space that opens the same live chat)

**The model never executes anything.** It returns a tool name and arguments as text. `run_tool()` checks the name, runs the Python function and sends the result back.

## Requirements

| Task | Where |
|---|---|
| **Part 1** Hand-written JSON schemas for `get_time` and `calculate` | `tools.py`, `agent_loop.ipynb` |
| `DISPATCH` dictionary; an unknown tool returns an error string; no `globals()` | `tools.py` -> `run_tool()` |
| `calculate` uses `ast` with whitelisted operators, no `eval` | `tools.py` -> `_evaluate()` |
| **Part 2** `run_agent(user_message)` as a while-loop | `agent.py` |
| Several tool calls in one response; assistant message before the tool results | `agent.py`, inner `for` loop |
| Maximum of 8 iterations, then a clean stop | `config.MAX_ITERATIONS`, `STOP_MESSAGE` |
| Tool errors returned to the model | `try/except` in `run_tool()` |
| Log of tool name, arguments and result | `log.info` in `agent.py` |
| **Part 3** Digital twin prompt with `about_me.md` as context | `config.twin_system_prompt()` |
| `record_user_details(email, name)` and `record_unknown_question(question)` | `tools.py` |
| Push notification by Pushover or ntfy.sh, printed if there is no key | `tools.py` -> `push()` |
| Notebook refactored to modules | `agent_loop.ipynb` -> `config.py`, `tools.py`, `agent.py`, `app.py` |
| **Part 4** Gradio `gr.ChatInterface` | `app.py` |
| Public deployment, keys in the host's secrets | `modal_app.py` |
| Page design (addition) | `theme.py`, `assets/` |

## The loop

```
user message -> model + tool schemas
                  |
      tool calls? -- no --> final text
                  |
                 yes
                  |
   append the assistant message
   run each tool, append each result
                  |
   call the model again (8 times at most)
```

## Run

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python agent.py      # Parts 1-2: two tools and the step log
python app.py        # Parts 3-4: the digital twin at http://127.0.0.1:7860
```

The default model is `qwen2.5:7b` on Ollama. For `gpt-6-luna`, also set `LLM_REASONING_EFFORT=none`. Any OpenAI-compatible server works by changing `.env`.

Tests use a fake model client, so they need no key:

```
pip install -r requirements-dev.txt
python -m pytest
```

A run with a real model is in `REAL_MODEL_CHECK.md`.

## Deploy

The page runs on Modal. `modal_app.py` copies the code without `.env` and sends the keys separately as a Modal secret:

```
pip install modal
modal setup
modal deploy modal_app.py
```

The task names Hugging Face Spaces. Three hosts were compared: Hugging Face Spaces, Render and Modal. The comparison, the limits of the chosen host and the model evaluation are in [NOTES.md](NOTES.md).

## Design notes

- The public twin is offered only its own two tools. A request for any other tool gets the unknown-tool error.
- `calculate` also limits expression length, exponents and result size, so an input such as `9**9**9` cannot freeze the app.
- Keys are read from `.env` locally and from the host's secrets online. `.env` is in `.gitignore`.
- The app answers at most 100 messages a day (`MAX_MESSAGES_PER_DAY`), to protect the API budget. The count restarts with the server.
- Visitors are told that unanswered questions and the contact details they leave are sent to the owner.

## License

MIT. See `LICENSE`.
