# Andre J. Morgan 3/17/2026

import sys, os
import smtplib
import mimetypes
from email.message import EmailMessage
from PyQt6.QtWidgets import QApplication, QMainWindow, QFileDialog
from PyQt6.QtGui import QTextCharFormat, QFont
from ui_mainWindow import Ui_MainWindow
from ui_recipients import Ui_mainWindow as Ui_RecipientWindow

if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

LOGO_PATH = os.path.join(BASE_DIR, "TIS.png")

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
    SIGNATURE_HTML = """
        <p>--</p>
        <p style="color: blue !important; font-size: 24px;"><strong>Total Ice Solutions, Inc.</strong></p>
        <p>Sandra Brown</p>
        <p>(386) 852-4423</p>
        <img src="cid:logo" alt="Logo" style="height:150px; width:auto;">
        """

    def __init__(self, recipient_window):
        super().__init__()
        self.setupUi(self)
        self.recipient_window = recipient_window

        self.attachments = []

        self.actionBold.triggered.connect(self.toggle_bold)
        self.actionItalic.triggered.connect(self.toggle_italic)
        self.actionUnderline.triggered.connect(self.toggle_underline)
        self.actionAttach_Files.triggered.connect(self.attach_files)

    def toggle_bold(self):
        current_format = self.textEdit.currentCharFormat()

        is_bold = current_format.fontWeight() == QFont.Weight.Bold

        new_format = QTextCharFormat()
        if is_bold:
            new_format.setFontWeight(QFont.Weight.Normal)
        else:
            new_format.setFontWeight(QFont.Weight.Bold)

        self.textEdit.mergeCurrentCharFormat(new_format)

    def toggle_italic(self):
        current_format = self.textEdit.currentCharFormat()

        is_italic = current_format.fontItalic()

        new_format = QTextCharFormat()
        new_format.setFontItalic(not is_italic)

        self.textEdit.mergeCurrentCharFormat(new_format)

    def toggle_underline(self):
        current_format = self.textEdit.currentCharFormat()
        is_underline = current_format.fontUnderline()

        new_format = QTextCharFormat()
        new_format.setFontUnderline(not is_underline)

        self.textEdit.mergeCurrentCharFormat(new_format)

    def attach_files(self):
        # NEW METHOD — opens a native file picker, lets user select multiple files
        paths, _ = QFileDialog.getOpenFileNames(
            self,
            "Select Files to Attach",
            "",
            "All Files (*)"
        )
        self.attachments.extend(paths)

    def send_emails(self):
        subject = self.lineEdit.text()

        # .toHtml() preserves bold/italic/underline formatting the user applied via the toolbar.
        body_html = self.textEdit.toHtml()

        # Build the full HTML, adding the signature only if the checkbox is checked.
        if self.checkBox.isChecked():
            full_html = f"<html><body>{body_html}{self.SIGNATURE_HTML}</body></html>"
        else:
            full_html = f"<html><body>{body_html}</body></html>"

        emails = self.recipient_window.get_recipients()

        sender_email = "totalicesolutionsinc@gmail.com"
        app_password = "app password"

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(sender_email, app_password)

            for recipient in emails:
                msg = EmailMessage()
                msg["Subject"] = subject
                msg["From"] = sender_email
                msg["To"] = recipient

                msg.set_content(self.textEdit.toPlainText())

                msg.add_alternative(full_html, subtype="html")

                if self.checkBox.isChecked():
                    html_part = msg.get_payload()[-1]
                    with open(LOGO_PATH, "rb") as f:
                        html_part.add_related(f.read(), maintype="image", subtype="png", cid="logo")

                for filepath in self.attachments:
                    mime_type, _ = mimetypes.guess_type(filepath)
                    if mime_type is None:
                        mime_type = "application/octet-stream"
                    maintype, subtype = mime_type.split("/", 1)

                    with open(filepath, "rb") as f:
                        file_data = f.read()

                    filename = filepath.split("\\")[-1]
                    msg.add_attachment(file_data, maintype=maintype, subtype=subtype, filename=filename)

                smtp.send_message(msg)
                # print(f"Sent to {recipient}")  SENT CONFIRMATION IS PENDING FEATURE

        self.close()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = RecipientWindow()
    window.show()
    sys.exit(app.exec())