import csv
import os
import random
import smtplib
import ssl
import sys
from email.message import EmailMessage
from pathlib import Path
import ssl
import certifi
# ================== CONFIGURATION ==================

# Set this to False when you're ready to actually send emails.
DRY_RUN = False

# Email server configuration (example for Gmail with app password).
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587  # 465 for SSL, 587 for STARTTLS

SENDER_EMAIL = "sender_email@email.com"
SENDER_PASSWORD = "XXXXXXXXXXXXXXXXXXXXXXXX"
SENDER_NAME = "IMI Secret Santa Organizer"

EMAIL_SUBJECT = "Your Secret Santa Assignment 🎁"

# You can customize this template. Available placeholders:
# {giver_name}, {receiver_name}
EMAIL_BODY_TEMPLATE = """Hi {giver_name},

Ho ho ho! 🎅 You have been chosen as a Secret Santa!

You will be the Secret Santa for: **{receiver_name}**

Some additional info you might want to add:
- Budget: 1500 din
- Gift exchange date: 31st December
- Please keep it secret and have fun choosing the gift!

Best wishes,
{sender_name}
"""


# ================== CORE LOGIC ==================


def read_participants(csv_path):
    """
    Reads participants from a CSV file.
    Supports:
    - with header: name,email
    - without header: Name,Email on each line
    Returns a list of dicts: [{ "name": ..., "email": ... }, ...]
    """
    participants = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        rows = list(reader)

    if not rows:
        raise ValueError("CSV file is empty.")

    # Detect header: if first row has '@' in second column, we assume it's data, not header.
    first_row = rows[0]
    start_index = 0
    if len(first_row) >= 2 and "@" not in first_row[1]:
        # Probably a header
        start_index = 1

    for row in rows[start_index:]:
        if len(row) < 2:
            continue  # skip incomplete lines
        name = row[0].strip()
        email = row[1].strip()
        if not name or not email:
            continue
        participants.append({"name": name, "email": email})

    if len(participants) < 2:
        raise ValueError("Need at least 2 valid participants in the CSV.")

    return participants


def make_derangement(n):
    """
    Returns a list `perm` of length n that is a derangement of [0..n-1]:
    perm[i] != i for all i and perm is a permutation.
    Simple shuffle-until-deranged approach (fine for typical Secret Santa sizes).
    """
    indices = list(range(n))
    while True:
        random.shuffle(indices)
        if all(i != indices[i] for i in range(n)):
            return indices


def create_pairs(participants):
    """
    Given a list of participants (list of dicts),
    returns a list of (giver, receiver) tuples.
    """
    n = len(participants)
    deranged_indices = make_derangement(n)

    pairs = []
    for giver_idx, receiver_idx in enumerate(deranged_indices):
        giver = participants[giver_idx]
        receiver = participants[receiver_idx]
        pairs.append((giver, receiver))
    return pairs

def create_secure_context():
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.verify_mode = ssl.CERT_REQUIRED
    ctx.check_hostname = True
    ctx.load_verify_locations(cafile=certifi.where())
    return ctx

def send_email(giver, receiver):
    """
    Sends an email to `giver` informing them that they are Secret Santa for `receiver`.
    giver and receiver are dicts with "name" and "email".
    """
    msg = EmailMessage()
    msg["Subject"] = EMAIL_SUBJECT
    msg["From"] = f"{SENDER_NAME} <{SENDER_EMAIL}>"
    msg["To"] = giver["email"]

    body = EMAIL_BODY_TEMPLATE.format(
        giver_name=giver["name"],
        receiver_name=receiver["name"],
        sender_name=SENDER_NAME,
    )
    msg.set_content(body)

    if DRY_RUN:
        print("---- DRY RUN ----")
        print(f"Would send to: {giver['name']} <{giver['email']}>")
        print(f"Subject: {EMAIL_SUBJECT}")
        print(body)
        print("-----------------\n")
        return

    # Actually send the email
    context = create_secure_context()

    try:
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=30) as server:
            server.ehlo()
            server.starttls(context=context)
            server.ehlo()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(msg)
    except Exception as e:
        print(f"Error sending email to {giver['name']} <{giver['email']}>: {e}")


def main():
    if len(sys.argv) != 2:
        script_name = Path(sys.argv[0]).name
        print(f"Usage: python {script_name} participants.csv")
        sys.exit(1)

    csv_path = sys.argv[1]
    if not Path(csv_path).exists():
        print(f"Error: file '{csv_path}' does not exist.")
        sys.exit(1)

    participants = read_participants(csv_path)
    print(f"Loaded {len(participants)} participants.")

    pairs = create_pairs(participants)

    print("Generated Secret Santa pairs.")

    # Optional: print pairings in console (ONLY in DRY_RUN to not spoil surprise)
    if DRY_RUN:
        print("Pairings (for debug, will NOT send emails):")
        for giver, receiver in pairs:
            print(f"{giver['name']} -> {receiver['name']}")
        print("")

    # Send emails
    for giver, receiver in pairs:
        send_email(giver, receiver)

    if DRY_RUN:
        print("DRY_RUN is ON: No emails were actually sent.")
    else:
        print("All emails sent!")


if __name__ == "__main__":
    main()
