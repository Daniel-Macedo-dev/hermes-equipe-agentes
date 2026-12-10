# Ad-hoc task for the Hermes Cloud web agent (Grok, X research)

The instance dashboard API has no chat-send route. Run a one-off task as a one-shot cron job, from the authenticated Orca browser tab (find the page id by URL `*.agents.nousresearch.com` in `orca tab list --json`):

1. `POST /api/cron/jobs?profile=default` with `{name, prompt, schedule:'0 0 1 1 *', repeat:1, deliver:'local'}` (schedule is required; pick a far date so it will not fire alone).
2. `POST /api/cron/jobs/<id>/trigger?profile=default` to run it now.
3. Read the result later: `GET /api/cron/jobs/<id>/runs`, then `/api/sessions/<session>/messages?profile=default`.

Pitfalls:
- `orca eval` can print "Timed out waiting for the Orca runtime" while the fetches still ran. List the jobs with a GET before retrying, or you create duplicates.
- A trigger answering 409 "already running or claimed" means the first trigger worked.
- The Grok model on the Nous route may read X through public mirrors (no native x_search). Ask the prompt to mark the route and confidence per item.
