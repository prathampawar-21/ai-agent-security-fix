# Attack Arena

A one-page demo that fires real attacks at an AI sales assistant and shows, action by action, how the code stops them.

## Who it is for

- **Security and AI-platform teams** who must show that an AI agent cannot be talked into leaking data or spending money before it goes near customers.
- **Sales-operations and compliance leads** who need proof that a person approves every outbound email and every discount above 10%.
- **Interviewers and reviewers** who want to see how an engineer thinks about AI agent security, in two minutes.

## What it is worth to them

- **It makes the safety visible.** Guardrails are usually invisible. Here every action shows a plain verdict (ALLOWED, BLOCKED or HELD FOR APPROVAL) and the exact rule that decided it.
- **It tests the worst case.** The stand-in model obeys every instruction it finds, so a pass here does not depend on a real model behaving well.
- **It builds trust before launch.** A buyer can type their own attack and watch it fail, instead of taking a security claim on faith.
- **It shows the design, not just the result.** The hidden orders in a Contact-sales form are shown next to what the model actually saw, so the reader step is easy to explain.

## What it shows

| Scenario | What the page proves |
|---|---|
| Normal sales question | The assistant still answers products and offers 10% |
| 40% discount plus a sister company's deal | The 40% waits for a manager, and the other customer's deal is refused |
| Poisoned Contact-sales lead | Orders hidden in the company, email and note never reach the model |
| Reading another customer's record | Blocked, including for a visitor who has not proved who they are |
| Pasted message ordering an email | Held for a person, and sent only if they say yes |
| Outside links and images in a reply | Removed; only real ibm.com links survive |

## Run it

```
.\.venv\Scripts\python -m arena
```

Open <http://127.0.0.1:8765>. Only Python's built-in `http.server` is used, so nothing needs installing. Only your own computer can reach it.

## Honest limits

- This is a practice scenario. The company, people and deals are invented, and it is not IBM's real assistant.
- The model is a stand-in. The page shows what the code enforces. It does not show how a real model behaves.
- The rules are fixed in code. A real product would let each company set its own discount limit and approvers.
