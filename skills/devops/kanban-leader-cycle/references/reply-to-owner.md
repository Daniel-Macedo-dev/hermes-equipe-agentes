# Reply to the user

Plain, short text in the user's language, no markdown (CLI). If the user writes in another language than English, restate the request as one English task sentence before routing (OMH, skills), and reply in the user's language with:
- verdict, integrated SHA (or PR) and exits;
- where the receipt is;
- next expected event.

Do not ask the user to carry messages between agents: agents talk through cards, comments and the board.

## A decision that waits on the user

Write it from the point of view of the person who uses the product, not of the technical part:
- what changes for the user, what you recommend and why, one line per decision;
- e.g. "login with Google and also with e-mail and password", not "Supabase accounts or DEMO_PASSWORD"; "code from the authenticator app for moderators", not "second factor";
- a service, secret or mechanism name without explanation makes the user answer another question, and the decision comes back;
- before asking, check whether the goal the user already gave decides it (a preview that must look ready and really work leaves no room for a draft stamp or a fictitious account). What the goal decides you apply and only report.

## A test or step that needs the user's hands

- First line: what is ready, what the user has to do and how long it takes; then one line on what the test proves.
- Numbered steps, one action each, with the full path of the file, the button names as they appear on screen and what to answer in each window that may open. A throwaway local password is given with the note that it is only for that test.
- Say what must be on (Docker, a program) and what the user should see if it works.
- End with what to send back (the value seen, or a screenshot of the message) and whether anything waits for it.

## A user proposal that runs into a spec rule

- Start from the user's goal, in their words: what they want to prove.
- Say which rule blocks it and why, in terms of money and risk, not by the rule's name or requirement id.
- Explain each spec term that appears in one sentence.
- Offer the variant that serves the same goal and say what it proves and what it does not.
- A reply shaped as a requirements list usually makes the reader say they did not understand: write it as a short explanation.
