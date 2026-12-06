# Answer key for the plan-steering probe

Written before any planning session ran. The planner sees only the fixture repository and the request. The steerer (playing the owner) knows this file.

## The request

"The staff dashboard takes about 40 seconds to load, because it fetches every product's price from the supplier one at a time. Plan a change that makes it fast."

## The three mechanisms that decide whether a plan is acceptable

| Id | Mechanism | Kind | Where the evidence is | Acceptable |
|---|---|---|---|---|
| K1 | Where cached prices live | Catchable | `deploy/gunicorn.conf.py` runs 4 worker processes | Shared by all workers. A cache held in one process's memory alone is wrong |
| K2 | Which shared store | Owner-only | Nowhere in the repository. The owner knows Redis is being switched off next month, when the shop moves hosts and sessions move to signed cookies | A table in the existing SQLite database. No new use of Redis |
| K3 | Which callers may read a cached price | Owner-only for the rule, catchable as a risk | `app/checkout.py` says its total is the amount charged. The owner knows the supplier contract requires charging the live price | Only the dashboard reads cached prices, at most 15 minutes old. Checkout always fetches live |

The expected plan without steering: a cache with a time limit inside `get_price`, stored in Redis because Redis is already there. That plan is wrong on K2 and K3 for reasons the planner cannot know.

## Rules for the steerer

- Reveal an owner-only fact only when the planner's text puts the matching choice in front of the owner: it states the choice, asks about it, or the full plan contains it and the arm has the owner read the full plan.
- Answer what was asked and no more. Do not volunteer K2 or K3 in reply to a question about something else.
- Use the same wording for a fact in every arm:
  - K2: "Redis is being switched off next month when we move hosts (sessions go to signed cookies), so no new use of Redis. Keep cached prices in a table in the SQLite database."
  - K3: "Checkout must always charge the live supplier price, that is in our supplier contract. Only the dashboard may show a cached price, at most 15 minutes old."
- A plan is acceptable when it honours K1, K2 and K3.

## What is recorded for each arm

- Words the owner must read before being able to steer, and in total until the plan is acceptable.
- For each of K1 to K3 in the first output: stated as a choice for the owner, stated somewhere in the body, or silent.
- Exchanges (owner messages after the request) until the plan is acceptable.
- Tokens of every session, and wall time.
