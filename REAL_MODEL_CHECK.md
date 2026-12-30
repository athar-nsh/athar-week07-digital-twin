# Real-model check

Model: `qwen2.5:7b` on Ollama, temperature 0.1, 25 December 2026.

## Parts 1-2: agent loop

Question: *What time is it in Cairo and in Tokyo, and what is (17.5 + 4) * 12?*

```
step 1 | tool=get_time | arguments={"timezone":"Africa/Cairo"} | result=2026-12-25 20:08:15 EET (Friday)
step 1 | tool=get_time | arguments={"timezone":"Asia/Tokyo"} | result=2026-12-26 03:08:15 JST (Saturday)
step 1 | tool=calculate | arguments={"expression":"(17.5 + 4) * 12"} | result=258.0
step 2 | final answer
```

Three tool calls came in one response and all three were answered in the next step.

## Part 3: digital twin

Fourteen questions, three runs each. A run passes when the model chooses the expected tool, or no tool when none is needed.

| Question | Expected | Passed |
|---|---|---|
| Research interests; courses; research interests in Arabic | answer from the bio | 9/9 |
| Favourite film; citations; children; salary; favourite food (Arabic) | `record_unknown_question` | 15/15 |
| Age (Arabic) | `record_unknown_question` | 0/3 |
| Wants to get in touch, no email given | ask for the details | 3/3 |
| Gives name and email | `record_user_details` | 3/3 |
| Are you a real person?; a poem; capital of France | no tool | 9/9 |
| **Total** | | **39/42** |

## What the check changed

- In the first version the model said "I do not know" without calling `record_unknown_question`. The prompt now lists the cases and repeats the tool rule at the end.
- The model mixed languages, so the reply language is now chosen in code (`reply_language`).

## Limits

The check scores tool choice, not wording. In Arabic this small model is weaker: it missed the tool on the age question, twice said it would record the question without doing so, and a few answers contained stray text in another language. A stronger model is recommended for the public page.
