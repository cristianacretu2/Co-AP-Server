# CoAP Server

A CoAP (Constrained Application Protocol) server implemented from scratch in Python over UDP, including a graphical client interface.

## Overview

This project implements the CoAP application-layer protocol (RFC 7252) without relying on an existing CoAP library, covering message encoding/decoding, reliability handling, and RESTful resource operations with file management on the server side.

## Features

- **Message handling:** manual encoding/decoding of CoAP messages over UDP
- **Reliability:** support for Confirmable (CON) and Non-confirmable (NON) message types
- **RESTful methods:** GET, POST, PUT, DELETE, mapped to file operations on the server
- **GUI client:** a graphical interface (`gui.py`) for interacting with the server without using raw sockets
- **File management:** server-side storage and retrieval of resources

## Tech Stack

- **Language:** Python
- **Networking:** raw UDP sockets (no external CoAP library)

## Project Structure

```
Co-AP-Server/
├── coap/           # Core CoAP protocol implementation (encoding, decoding, message handling)
├── client/         # Client-side code
├── documentatie/   # Project documentation
├── gui.py          # Graphical client interface
└── main.py         # Server entry point
```

## How to Run

```bash
# Start the server
python main.py

# In a separate terminal, run the GUI client
python gui.py
```

## What I Learned

This project improved my understanding of application-layer protocols, UDP-based networking, manual message parsing, and modular server architecture design — including how to implement protocol reliability (CON/NON handling) without relying on TCP.

