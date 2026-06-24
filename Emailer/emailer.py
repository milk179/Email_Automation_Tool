# Andre J. Morgan 3/17/2026

import smtplib
from email.message import EmailMessage

sender_email = "Totalicesolutions@gmail.com"
app_password = "your_app_password"

emails = [ # This is the list of emails to send to

    "email@gmail.com",
    "email@gmail.com",
    "email@gmail.com"
]

with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:

    smtp.login(sender_email, app_password)


    for recipient in emails:

        msg = EmailMessage()
        msg["Subject"] = "Your Subject" # Write the subject of the email here
        msg["From"] = sender_email
        msg["To"] = recipient


        reciStrip = recipient.split("@")[0]

        msg.set_content(f"Hello {reciStrip}, \n\n ") # Body message is written here

        smtp.send_message(msg)
        print(f"Sent to {recipient}")