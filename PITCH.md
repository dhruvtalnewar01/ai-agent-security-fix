# Approval Desk

A manager's queue in front of an AI sales assistant. The assistant answers questions, books demos and offers up to 10% off on its own. Every email and every bigger discount waits on one page until a person clicks Approve or Deny.

## Who it is for

- **Sales leaders** at companies that want an AI assistant talking to customers but cannot let it give away discounts or send email unchecked.
- **Compliance and security teams** who must be able to say that a named person approved everything that left the building.
- **Teams building sales agents**, who need a ready-made human-approval step instead of writing their own.

## What it is worth to them

- **Protects margin.** A discount above 10% cannot be applied until a manager says yes. If the manager says no, it is not applied. If yes, it goes through exactly as asked.
- **Protects customer data.** The assistant can read, book and discount only for the customer the visitor has proved they are. A stranger's hidden order to email another customer's deal has no effect.
- **Gives a clear answer when something goes wrong.** The page shows what was asked, what waited, what the manager decided and what actually went out, with blocked actions listed.
- **Safe even if the AI is tricked.** The rules are in the code of each tool, not in the AI's instructions. The tests run a pretend AI that obeys every instruction it finds, and the assistant still passes all 9 of them.

## How it works

- `assistant/` holds the safe sales assistant: verified-customer checks, approval for emails and big discounts, an ibm.com-only link filter, and a lead-form reader that keeps a stranger's words away from the AI.
- `desk/` adds the manager's queue. Each Approve or Deny click re-runs the real assistant with the decision, so the desk never applies anything itself.
- One page, built on Python's standard library only. Nothing to install beyond the project itself.

## Run it

```
python -m desk.server
```

Open http://127.0.0.1:8000. A terminal version is `python -m desk.demo`.

## Status

First version. The AI is a pretend stand-in that obeys every instruction, which is the worst case on purpose. Decisions are held in memory and are lost when the server stops.
