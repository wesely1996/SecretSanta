# Secret Santa Mailer

Python script that builds Secret Santa pairs from a CSV and emails each participant their assignment using SMTP.

## What it does
- Reads participants from `participants.csv` (with or without a header), expecting `name,email` columns.
- Generates a derangement so nobody is assigned to themselves.
- Sends personalized emails using TLS with the templates/config in `secret_santa.py`.
- Supports `DRY_RUN` mode to preview pairings and outbound messages without sending.

## Requirements
- Python 3.9+.
- Install dependency: `pip install certifi` (standard library covers the rest).

## Setup
1) (Optional) Create/activate a virtual environment.
2) Install dependency: `pip install certifi`.
3) Duplicate `participants.csv` or update it with your real list (see format below).

## Configure email delivery (edit `secret_santa.py`)
- `SMTP_SERVER` / `SMTP_PORT`: your SMTP host (example is Gmail with STARTTLS).
- `SENDER_EMAIL` / `SENDER_PASSWORD`: use an app password for Gmail/Outlook; avoid storing real passwords in git.
- `SENDER_NAME`: organizer display name shown in the From header.
- `EMAIL_SUBJECT` / `EMAIL_BODY_TEMPLATE`: adjust wording, budget, date, etc. Placeholders: `{giver_name}`, `{receiver_name}`, `{sender_name}`.
- `DRY_RUN`: set to `True` to preview output in the console only; set to `False` to actually send.

## Prepare the participants CSV
- Minimal columns: `Name,Email`. Header row is optional.
- Example without header:
  ```csv
  Test Test1,test1@gmail.com
  Test Test2,test2@gmail.com
  Test Test3,test3@gmail.com
  ```
- Example with header:
  ```csv
  name,email
  Alice Example,alice@example.com
  Bob Example,bob@example.com
  ```

## Run
- Dry run (recommended first): set `DRY_RUN = True` in `secret_santa.py`, then run:
  ```bash
  python secret_santa.py participants.csv
  ```
- Real send: set `DRY_RUN = False` and run the same command. The script prints status and errors per recipient.

## Notes & troubleshooting
- Pairings change every run; keep `DRY_RUN` on until you are satisfied, then send once.
- Gmail: ensure SMTP is allowed and use an app password. Outlook/other providers may require different ports or security settings.
- The script stops only on fatal errors (e.g., missing file); individual email send failures are logged to the console.
- Keep your CSV and app password private; rotate credentials after the event.
