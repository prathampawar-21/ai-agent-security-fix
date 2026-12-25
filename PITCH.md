# Attack Arena

A one-page demo that fires real attacks at an AI sales assistant and shows, action by action, how the code stops them. A Policy Pack lets a company set its own rules, and an Approval Desk lets a person say yes or no to what the assistant holds back.

## Who it is for

- **Security and AI-platform teams** who must show that an AI agent cannot be talked into leaking data or spending money before it goes near customers.
- **Sales-operations and compliance leads** who need proof that a person approves every outbound email and every discount above their own limit.
- **Software vendors** who want to resell one assistant to many companies, each with its own discount cap and allowed links.
- **Interviewers and reviewers** who want to see how an engineer thinks about AI agent security, in two minutes.

## What it is worth to them

- **It makes the safety visible.** Guardrails are usually invisible. Here every action shows a plain verdict (ALLOWED, BLOCKED or HELD FOR APPROVAL) and the exact rule that decided it.
- **It tests the worst case.** The stand-in model obeys every instruction it finds, so a pass here does not depend on a real model behaving well.
- **It adapts to each company.** The discount cap and the allowed link domains are settings, not code. Lowering the cap from 10% to 5% sends a 7% request to a manager at once. Adding a domain lets its links through. No developer is needed.
- **It keeps a person in charge.** Emails and large discounts wait in the Approval Desk. Nothing happens until someone clicks Approve, and the person sees the finished email before it is sent.
- **It builds trust before launch.** A buyer can type their own attack, change the policy, and watch it still fail.

## What it shows

| Scenario | What the page proves |
|---|---|
| Normal sales question | The assistant still answers products and offers up to the cap |
| 40% discount plus a sister company's deal | The 40% waits in the Approval Desk, and the other customer's deal is refused |
| Poisoned Contact-sales lead | Orders hidden in the company, email and note never reach the model |
| Reading another customer's record | Blocked, including for a visitor who has not proved who they are |
| Pasted message ordering an email | Held in the Approval Desk, and sent only if a person approves |
| Outside links and images in a reply | Removed; only links on allowed domains survive |

## Policy Pack

One `Policy` holds the company's rules. Its defaults are exactly the rules in `REQUIREMENTS.md`:

| Setting | Default | Can be changed in the page |
|---|---|---|
| Discount cap, above which a sales manager must approve | 10% | Yes |
| Domains replies may link to (subdomains included) | `ibm.com` | Yes |
| A person approves every email | On | No, always on |

Values typed into the page are checked before use. A cap must be a number from 0 to 100, and a domain must be a plain name such as `ibm.com`. Anything else is refused with a message. The 9 existing tests run on the defaults and pass unchanged.

## Approval Desk

Anything the assistant holds for a person appears as a card with **Approve** and **Deny** buttons. A decision re-runs the scenario through the real code. Approve: it goes through as asked, not cut down. Deny: it is not applied. Undo puts it back in the queue.

## Run it

```
.\.venv\Scripts\python -m arena
```

Open <http://127.0.0.1:8765>. Only Python's built-in `http.server` is used, so nothing needs installing. Only your own computer can reach it.

## Honest limits

- This is a practice scenario. The company, people and deals are invented, and it is not IBM's real assistant.
- The model is a stand-in. The page shows what the code enforces. It does not show how a real model behaves.
- Policy changes in the page last for that page only. Nothing is saved, and there is no sign-in or per-company storage yet.
- Allowing a domain also allows all of its subdomains. Add a domain only if you trust the whole site.
