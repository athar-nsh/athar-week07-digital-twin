# Design decisions and evaluation

31 December 2026.

## Hosting

| # | Host | What happened | Decision |
|---|---|---|---|
| 1 | Hugging Face Spaces (named in the task) | The free tier hosts Gradio Spaces only on ZeroGPU and requires an account older than 30 days. | Not suitable for a new account |
| 2 | Render | The dashboard, needed to register, timed out in two browsers and also over a mobile connection. Other sites opened normally. | Not reachable |
| 3 | Modal | Registered with GitHub and a phone code. Deployed from one file, `modal_app.py`. | **Used** |

### Limits of the Modal deployment

1. **Slow first visit.** The server stops when nobody uses it. The first visit after that took about 13 seconds in the test.
2. **The daily limit is approximate.** The count of 100 messages is kept in memory, so it starts again when the server restarts.
3. **Free credit is limited.** The free plan includes a monthly credit. If it runs out, the page can stop until the next month.
4. **Notifications are printed.** No Pushover or ntfy key is set, so unanswered questions and contact details appear only in the server log.

### What would improve it

- Add a Pushover or ntfy key, so notifications reach the phone.
- Keep the daily count in permanent storage.
- Run the app itself on Hugging Face Spaces when the account allows it. For now a free [static Space](https://huggingface.co/spaces/neural-lab-26/digital-twin) presents the project and opens the Modal page. It contains no Python code and no key.

## Models

| # | Model | Result | Used for |
|---|---|---|---|
| 1 | `qwen2.5:7b` on Ollama, first prompt | Said "I do not know" without calling `record_unknown_question` | - |
| 2 | `qwen2.5:7b`, revised prompt | Right tool choice in 39 of 42 runs. Weaker in Arabic | Development, at no cost |
| 3 | `gpt-6-luna` | First request refused: tools need `reasoning_effort` set to `none`. After that setting, the lab question and the twin questions worked, including the Arabic one that `qwen2.5:7b` missed | The public page |

`gpt-6-luna` was tried on a few questions only, to save the shared budget, so there is no score for it.

## Findings

- Tests with a fake model prove the code. They do not prove the model's behaviour: all tests passed while the first prompt still skipped a tool.
- The wording of the prompt and of the tool description changes which tool is called, so each change was measured.
- Free hosting conditions change, so they should be checked at deployment time.
- Keys stay in the host's secrets, so changing the host did not need any change in the agent code.
