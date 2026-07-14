# Andre J. Morgan 3/17/2026

import sys
import smtplib
from email.message import EmailMessage
from PyQt6.QtWidgets import QApplication, QMainWindow
from ui_mainWindow import Ui_MainWindow
from ui_recipients import Ui_mainWindow as Ui_RecipientWindow

class RecipientWindow(QMainWindow, Ui_RecipientWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.pushButton.clicked.connect(self.on_done)

    def on_done(self):
        self.close()
        self.main_window = MainWindow(self)
        self.main_window.show()
        self.main_window.pushButton.clicked.connect(self.main_window.send_emails)

    def get_recipients(self):
        text = self.plainTextEdit.toPlainText()
        emails = [line.strip() for line in text.splitlines() if line.strip()]
        return emails

class MainWindow(QMainWindow, Ui_MainWindow):
    def __init__(self, recipient_window):
        super().__init__()
        self.setupUi(self)
        self.recipient_window = recipient_window

    def send_emails(self):
        subject = self.lineEdit.text()
        body = self.textEdit.toPlainText()
        emails = self.recipient_window.get_recipients()

        sender_email = "Totalicesolutions@gmail.com"
        app_password = "your_email_password"

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(sender_email, app_password)

            for recipient in emails:
                msg = EmailMessage()
                msg["Subject"] = subject
                msg["From"] = sender_email
                msg["To"] = recipient
                msg.set_content(body)

                smtp.send_message(msg)
                #print(f"Sent to {recipient}")  SENT CONFIRMATION IS PENDING FEATURE

        self.close()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = RecipientWindow()
    window.show()
    sys.exit(app.exec())