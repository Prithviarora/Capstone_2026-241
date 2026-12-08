# Q-Vault: A Quantum-Backed Hardware Security Module

Q-Vault is a hardware-assisted file security prototype that combines an optical detector setup, an ESP32 microcontroller, and a Python desktop application. The project explores the collection and analysis of physical detector events and demonstrates secure file encryption and decryption.

> **Project status:** Prototype / Academic Capstone Project  
> **CPG No.:** 2026-241

## 1. Project Overview

Q-Vault is designed to explore how an optical event-generation setup can be integrated with a software-based file-security workflow.

The hardware captures events from two photodetector channels. An ESP32 sends the captured event records to a Python desktop application over USB serial. The application can save the captured data, perform preliminary randomness diagnostics, and demonstrate file encryption and decryption.

The current prototype uses the operating system's cryptographically secure random number generator for AES key and nonce generation. The captured optical data is used for research and analysis and is **not currently used as the cryptographic key source**.

## 2. Objectives

- Develop an optical detector-based event capture setup.
- Interface the detector circuit with an ESP32 microcontroller.
- Transfer captured events to a Python desktop application.
- Save and analyse raw detector-event data.
- Apply Von Neumann extraction to the captured bitstream.
- Perform preliminary statistical randomness diagnostics.
- Demonstrate file encryption and decryption using AES-256-GCM.

## 3. System Architecture

The prototype consists of the following components:

1. **Optical source:** 650 nm red laser module.
2. **Beam splitter:** 50:50 optical beam splitter.
3. **Photodetectors:** Two BPW34 photodiodes.
4. **Signal conditioning:** Transimpedance amplifier, RC filtering and LM393 comparator stages.
5. **Microcontroller:** ESP32 DevKit V1.
6. **Communication:** USB serial connection through a CH340 bridge.
7. **Desktop application:** Python GUI for event capture, analysis and file encryption/decryption.

## 4. Implemented Features

### Hardware and Data Acquisition
- Captures detector events through the ESP32.
- Records channel information, timestamps and detector states.
- Transfers event records through USB serial communication.
- Supports saving captured events as CSV files.

### Randomness Analysis
- Converts detector-state records into a raw bitstream.
- Applies Von Neumann extraction.
- Calculates binary Shannon entropy estimates.
- Calculates an empirical Most Common Value (MCV) estimate.
- Includes preliminary Frequency (Monobit), Block Frequency and Runs diagnostics.
- Includes exploratory Repetition Count and Adaptive Proportion diagnostics.

**Note:** These are preliminary diagnostics. They do not establish quantum origin, certified entropy, independence, unpredictability or cryptographic security. The exploratory Repetition Count and Adaptive Proportion checks are not claimed as validated NIST SP 800-90B tests.

### File Encryption and Decryption
- Encrypts files using AES-256-GCM.
- Generates a 32-byte encryption key using Python's operating-system-backed secure random generator.
- Generates a 12-byte nonce.
- Saves encrypted output in the `.qvault` format.
- Stores the encryption key separately in a `.key` file.
- Supports decryption and recovery of the original file.

## 5. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Desktop application |
| Tkinter | Graphical user interface |
| PySerial | Serial communication |
| Cryptography library | AES-256-GCM encryption |
| ESP32 | Hardware event acquisition |
| Arduino IDE | ESP32 firmware development |
| CSV | Raw event-data storage |

## 6. Hardware Requirements

- ESP32 DevKit V1
- 650 nm red laser module
- 50:50 optical beam splitter
- 2 × BPW34 photodiodes
- TL072H operational amplifier
- LM393 comparator stages
- RC filter components
- Supporting resistors, capacitors and potentiometers
- USB cable
- Optical enclosure / black-lined box

## 7. Software Requirements

- Windows operating system
- Python 3
- Arduino IDE
- ESP32 board support package
- USB-to-serial CH340 driver

### Python Dependencies

Install the required Python packages:

```bash
pip install pyserial cryptography
```

Tkinter is generally included with standard Windows Python installations.

## 8. Repository Structure

```text
Q-Vault/
│
├── qvault_gui.py
│   └── Python desktop application
│
├── qvault.ino
│   └── ESP32 firmware
│
├── README.md
│   └── Project documentation
│
└── raw_events.csv
    └── Example captured event data (if included)
```

*The filenames and folder structure above should match the files actually uploaded to the repository.*

## 9. How to Run the Project

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd Q-Vault
```

### Step 2: Install Dependencies

```bash
pip install pyserial cryptography
```

### Step 3: Upload ESP32 Firmware

1. Open `qvault.ino` in Arduino IDE.
2. Select the appropriate ESP32 board.
3. Select the connected COM port.
4. Compile and upload the firmware.

### Step 4: Connect the Hardware

Connect the ESP32 to the computer using USB. Ensure the detector circuit is connected correctly and the CH340 serial driver is installed.

### Step 5: Run the Python Application

```bash
python qvault_gui.py
```

Select the correct serial port and connect to the ESP32.

### Step 6: Capture and Analyse Events

- Start event capture.
- Save the captured records as a CSV file.
- Analyse the captured detector-state data.
- Review the preliminary randomness diagnostic results.

### Step 7: Test File Encryption and Decryption

- Select a file for encryption.
- Generate the encrypted `.qvault` file and separate `.key` file.
- Use the corresponding key to decrypt the file.
- Verify that the recovered file matches the original.

## 10. Security Design and Current Limitations

The current prototype demonstrates AES-256-GCM file encryption and decryption. However, the following limitations apply:

- Optical detector events are not yet validated as a cryptographically secure entropy source.
- Statistical tests alone cannot prove quantum randomness.
- AES keys and nonces are generated using the computer's secure operating-system random generator, not the optical detector output.
- ML-KEM-768 has not been implemented in the current working prototype.
- HKDF-SHA-256 integration has not been implemented.
- Device-bound key management and tamper resistance are not implemented.
- The `.key` file must be stored securely and kept separate from the encrypted file.

Therefore, Q-Vault should be considered an experimental academic prototype rather than a certified Hardware Security Module (HSM) or a verified Quantum Random Number Generator (QRNG).

## 11. Future Scope

- Improve optical signal conditioning and detector calibration.
- Validate the entropy source using appropriate statistical and entropy-assessment procedures.
- Implement and integrate ML-KEM-768.
- Integrate HKDF-SHA-256 for key derivation.
- Explore deriving cryptographic keys from a validated physical entropy source.
- Implement secure device-bound key storage.
- Develop a dedicated PCB for improved hardware reliability.
- Conduct further security and performance testing.

## 12. References

- NIST FIPS 197 – Advanced Encryption Standard (AES).
- NIST SP 800-38D – Galois/Counter Mode (GCM).
- NIST FIPS 203 – Module-Lattice-Based Key-Encapsulation Mechanism Standard (ML-KEM).
- NIST SP 800-22 Rev. 1a – A Statistical Test Suite for Random and Pseudorandom Number Generators.
- NIST SP 800-90B – Recommendation for the Entropy Sources Used for Random Bit Generation.

---

**Q-Vault**  
Academic Capstone Project  
Department of Computer Science and Engineering  
Thapar Institute of Engineering and Technology
