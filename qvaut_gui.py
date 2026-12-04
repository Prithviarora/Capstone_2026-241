
import sys
import csv
import secrets
import math
from pathlib import Path

from PySide6.QtCore import QThread, Signal
from PySide6.QtWidgets import *

from serial import Serial
from serial.tools import list_ports
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


class Reader(QThread):

    line = Signal(str)
    status = Signal(str)

    def __init__(self, port):
        super().__init__()
        self.port = port
        self.running = True

    def run(self):
        try:
            with Serial(self.port, 115200, timeout=1) as s:

                self.status.emit("Connected: " + self.port)

                while self.running:

                    x = s.readline().decode(
                        errors="replace"
                    ).strip()

                    if x:
                        self.line.emit(x)

        except Exception as e:
            self.status.emit("Serial error: " + str(e))

        self.status.emit("Disconnected")

    def stop(self):
        self.running = False
        self.wait(1500)


 

def extract_vn(bits):

    out = []
    discard = 0

    for i in range(0, len(bits)-1, 2):

        p = bits[i:i+2]

        if p == "01":
            out.append("0")

        elif p == "10":
            out.append("1")

        else:
            discard += 1

    return "".join(out), discard


 

class App(QMainWindow):

    def __init__(self):

        super().__init__()

        self.setWindowTitle("Q-Vault Software")
        self.resize(850, 620)

        self.events = []
        self.reader = None

        # ESP32 EVENT VALIDATION
        self.event_received = False

        w = QWidget()
        self.setCentralWidget(w)

        v = QVBoxLayout(w)

        # TITLE

        title = QLabel("Q-VAULT")

        title.setStyleSheet(
            "font-size:28px;font-weight:bold;color:#2878d0"
        )

        v.addWidget(title)

        v.addWidget(
            QLabel(
                "Optical event capture • Experimental analysis • AES-256-GCM"
            )
        )

        row = QHBoxLayout()

        self.ports = QComboBox()

        self.refresh()

        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.refresh)

        self.conn = QPushButton("Connect")
        self.conn.clicked.connect(self.toggle)

        self.status = QLabel("Not connected")

        for x in [
            QLabel("COM Port"),
            self.ports,
            refresh_btn,
            self.conn,
            self.status
        ]:
            row.addWidget(x)

        v.addLayout(row)

        self.count = QLabel("Captured events: 0")
        v.addWidget(self.count)

        self.event_status = QLabel(
            "Waiting for ESP32 optical events..."
        )

        self.event_status.setStyleSheet(
            "color:#d97706;font-weight:bold"
        )

        v.addWidget(self.event_status)
 

        self.log = QTextEdit()
        self.log.setReadOnly(True)

        v.addWidget(self.log)

        row = QHBoxLayout()

        save_btn = QPushButton("Save CSV")
        save_btn.clicked.connect(self.save_csv)

        analyze_btn = QPushButton("Analyze CSV")
        analyze_btn.clicked.connect(self.analyze)

        row.addWidget(save_btn)
        row.addWidget(analyze_btn)

        v.addLayout(row)

        box = QGroupBox("File encryption / decryption")

        form = QFormLayout(box)

        r = QHBoxLayout()

        self.path = QLineEdit()

        browse_btn = QPushButton("Browse")
        browse_btn.clicked.connect(self.browse)

        r.addWidget(self.path)
        r.addWidget(browse_btn)

        rw = QWidget()
        rw.setLayout(r)

        form.addRow("File", rw)

        r = QHBoxLayout()

        self.encrypt_btn = QPushButton("Encrypt .qvault")

        self.encrypt_btn.clicked.connect(self.encrypt)

        # Initially disabled
        self.encrypt_btn.setEnabled(False)

        decrypt_btn = QPushButton("Decrypt .qvault")
        decrypt_btn.clicked.connect(self.decrypt)

        r.addWidget(self.encrypt_btn)
        r.addWidget(decrypt_btn)

        rw = QWidget()
        rw.setLayout(r)

        form.addRow("Action", rw)

        v.addWidget(box)

        v.addWidget(
            QLabel(
                "Important: Optical bits are research data only, "
                "not validated cryptographic randomness. "
                "AES keys/nonces use the computer's secure OS RNG. "
                "Keep .key file private."
            )
        )

    def refresh(self):

        self.ports.clear()

        for p in list_ports.comports():

            self.ports.addItem(
                p.device + " - " + p.description,
                p.device
            )

 
    def toggle(self):

        if self.reader and self.reader.isRunning():

            self.reader.stop()
            self.reader = None

            self.event_received = False

            self.encrypt_btn.setEnabled(False)

            self.event_status.setText(
                "ESP32 disconnected. Encryption disabled."
            )

            self.event_status.setStyleSheet(
                "color:#d97706;font-weight:bold"
            )

            self.conn.setText("Connect")

            return

        port = self.ports.currentData()

        if not port:

            QMessageBox.warning(
                self,
                "COM port",
                "Connect ESP32 and select COM port."
            )

            return

        self.event_received = False

        self.encrypt_btn.setEnabled(False)

        self.event_status.setText(
            "Waiting for optical events..."
        )

        self.conn.setEnabled(False)

        self.reader = Reader(port)

        self.reader.line.connect(self.got)
        self.reader.status.connect(self.serial_status)

        self.reader.finished.connect(
            self.reader_finished
        )

        self.reader.start()

        self.conn.setText("Disconnect")

 

    def serial_status(self, message):

        self.status.setText(message)

        if message.startswith("Serial error:"):

            self.event_received = False
            self.encrypt_btn.setEnabled(False)

            self.event_status.setText(
                "Serial connection error. Encryption disabled."
            )

            self.event_status.setStyleSheet(
                "color:#dc2626;font-weight:bold"
            )

 

    def reader_finished(self):

        self.event_received = False

        self.encrypt_btn.setEnabled(False)

        self.conn.setText("Connect")
        self.conn.setEnabled(True)

        self.event_status.setText(
            "ESP32 disconnected. Encryption disabled."
        )

        self.event_status.setStyleSheet(
            "color:#d97706;font-weight:bold"
        )

        self.reader = None
 

    def got(self, line):

        self.log.append(line)

        p = line.split(",")

        if (
            len(p) == 4
            and p[0] == "E"
            and p[1] in ("A", "B")
        ):

            try:

                ts = int(p[2])
                state = int(p[3])

                if state not in (0, 1):
                    return

                self.events.append(
                    (ts, p[1], state)
                )

                self.count.setText(
                    f"Captured events: {len(self.events)}"
                )

                # VALID EVENT RECEIVED
                self.event_received = True

                self.encrypt_btn.setEnabled(True)

                self.event_status.setText(
                    "Optical event received. Encryption enabled."
                )

                self.event_status.setStyleSheet(
                    "color:#16a34a;font-weight:bold"
                )

            except ValueError:
                pass

 

    def save_csv(self):

        if not self.events:

            QMessageBox.information(
                self,
                "No data",
                "No events captured."
            )

            return

        f, _ = QFileDialog.getSaveFileName(
            self,
            "Save events",
            "raw_events.csv",
            "CSV (*.csv)"
        )

        if not f:
            return

        if not f.lower().endswith(".csv"):
            f += ".csv"

        with open(f, "w", newline="") as h:

            w = csv.writer(h)

            w.writerow([
                "timestamp_us",
                "channel",
                "state"
            ])

            w.writerows(self.events)

        QMessageBox.information(
            self,
            "Saved",
            f"Saved {len(self.events)} events."
        )
 

    def analyze(self):

        f, _ = QFileDialog.getOpenFileName(
            self,
            "Open CSV",
            "",
            "CSV (*.csv)"
        )

        if not f:
            return

        ev = []

        try:

            with open(f, newline="") as h:

                for r in csv.DictReader(h):

                    try:

                        ev.append((
                            int(r["timestamp_us"]),
                            r["channel"],
                            int(r["state"])
                        ))

                    except (ValueError, KeyError):
                        pass

            ev.sort(key=lambda x: x[0])

            bits = "".join(
                "0" if x[1] == "A" else "1"
                for x in ev
            )

            out, drop = extract_vn(bits)

            n = len(out)

            ones = out.count("1")

            ratio = ones / n if n else 0

            entropy = 0

            if n:

                for p in (ratio, 1-ratio):

                    if p:
                        entropy -= p * math.log2(p)

            QMessageBox.information(
                self,
                "Preliminary diagnostics",

                f"Events: {len(ev)}\n"
                f"Candidate bits: {len(bits)}\n"
                f"Von Neumann output: {n}\n"
                f"Discarded pairs: {drop}\n"
                f"1-ratio: {ratio:.4f}\n"
                f"Binary Shannon estimate: {entropy:.4f} bits/bit\n\n"
                "This does NOT prove entropy, independence, "
                "unpredictability, or QRNG security."
            )

        except Exception as e:

            QMessageBox.critical(
                self,
                "Analysis Error",
                str(e)
            )
 

    def browse(self):

        f, _ = QFileDialog.getOpenFileName(
            self,
            "Select file",
            "",
            "All Files (*.*)"
        )

        if f:
            self.path.setText(f)


    def encrypt(self):

        # ESP32 EVENT VALIDATION

        if (
            not self.reader
            or not self.reader.isRunning()
            or not self.event_received
        ):

            QMessageBox.warning(
                self,
                "Optical Data Required",
                "Connect ESP32 and receive optical events before encryption."
            )

            self.encrypt_btn.setEnabled(False)

            return

        src = Path(self.path.text())

        if not src.is_file():

            QMessageBox.warning(
                self,
                "File",
                "Select an existing file."
            )

            return

        out, _ = QFileDialog.getSaveFileName(
            self,
            "Save .qvault",
            str(src) + ".qvault",
            "Q-Vault (*.qvault)"
        )

        if not out:
            return

        try:

            key = secrets.token_bytes(32)
            nonce = secrets.token_bytes(12)

            aad = b"QVAULT1"

            ct = AESGCM(key).encrypt(
                nonce,
                src.read_bytes(),
                aad
            )

            if not out.lower().endswith(".qvault"):
                out += ".qvault"

            Path(out).write_bytes(
                aad + nonce + ct
            )

            Path(out + ".key").write_bytes(key)

            QMessageBox.information(
                self,
                "Encrypted",

                f"Encryption successful!\n\n"
                f"Encrypted file:\n{out}\n\n"
                f"Key file:\n{out}.key\n\n"
                "Keep key file private and secure."
            )

        except Exception as e:

            QMessageBox.critical(
                self,
                "Encryption Failed",
                str(e)
            )

    def decrypt(self):

        src, _ = QFileDialog.getOpenFileName(
            self,
            "Select Encrypted Q-Vault File",
            "",
            "Q-Vault Files (*.qvault);;All Files (*.*)"
        )

        if not src:
            return

        keyf, _ = QFileDialog.getOpenFileName(
            self,
            "Select Matching Key File",
            "",
            "Key Files (*.key);;All Files (*.*)"
        )

        if not keyf:
            return

        default_name = Path(src).with_suffix("")

        out, _ = QFileDialog.getSaveFileName(
            self,
            "Save Decrypted File",
            str(default_name),
            "All Files (*.*)"
        )

        if not out:
            return

        try:

            b = Path(src).read_bytes()

            if len(b) < 35:
                raise ValueError(
                    "Encrypted file is incomplete."
                )

            if b[:7] != b"QVAULT1":
                raise ValueError(
                    "Invalid Q-Vault file."
                )

            key = Path(keyf).read_bytes()

            if len(key) != 32:
                raise ValueError(
                    "Invalid AES-256 key."
                )

            nonce = b[7:19]
            ciphertext = b[19:]

            plain = AESGCM(key).decrypt(
                nonce,
                ciphertext,
                b"QVAULT1"
            )

            Path(out).write_bytes(plain)

            QMessageBox.information(
                self,
                "Decryption Successful",

                f"Original file recovered successfully!\n\n"
                f"Saved at:\n{out}"
            )

        except Exception as e:

            QMessageBox.critical(
                self,
                "Decryption Failed",
                str(e)
            )
 

    def closeEvent(self, e):

        if self.reader and self.reader.isRunning():
            self.reader.stop()

        e.accept()



if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = App()
    window.show()

    sys.exit(app.exec())
9