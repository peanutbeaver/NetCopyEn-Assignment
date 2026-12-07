# NetCopy

A small client/server file transfer tool in Python that **checks every transferred file for integrity** using a checksum stored on a separate server.

NetCopy is made of three programs that talk to each other over TCP:

| Component | File | Role |
|---|---|---|
| **Checksum Server** | `checksum_srv.py` | Stores file checksums with an expiry time and serves them on request |
| **NetCopy Client** | `netcopy_cli.py` | Sends a file to the NetCopy Server and uploads its checksum |
| **NetCopy Server** | `netcopy_srv.py` | Receives the file, fetches the checksum and checks the result |

---

## How it works

```mermaid
sequenceDiagram
    participant C as NetCopy Client
    participant S as NetCopy Server
    participant K as Checksum Server

    C->>S: File bytes (streamed)
    C->>C: Compute checksum (MD5)
    C->>K: BE|file_id|60|length|checksum
    K-->>C: OK
    S->>K: KI|file_id
    K-->>S: length|checksum
    S->>S: Compute checksum of received file and compare
    S-->>S: Print "CSUM OK" or "CSUM CORRUPTED"
```

1. The **client** connects to the NetCopy Server and streams the file to it byte by byte.
2. While sending, the client computes the file's checksum, then stores it on the **Checksum Server** under a numeric file ID, valid for 60 seconds.
3. The **NetCopy Server** writes the incoming bytes to disk. When the transfer ends, it asks the Checksum Server for the checksum belonging to that file ID.
4. The server computes its own checksum of the received file, compares the two, and prints the result.

---

## Features

- File transfer over TCP sockets
- Integrity checking with a checksum (MD5)
- Checksum server that handles **several clients at once**
- Checksums expire on their own (checked lazily on the next request)
- Simple text-based protocol that is easy to read

---

## Requirements

- Python 3
- No external libraries (standard library only)

---

## Usage

Start the three components in separate terminals, **in this order**.

### 1. Checksum Server

```bash
python3 checksum_srv.py <ip> <port>
```

| Argument | Description |
|---|---|
| `ip` | Address to bind to (e.g. `localhost`) |
| `port` | Port to listen on |

The server runs until stopped and can serve multiple clients at the same time.

### 2. NetCopy Server

```bash
python3 netcopy_srv.py <srv_ip> <srv_port> <chsum_srv_ip> <chsum_srv_port> <file_id> <output_file>
```

| Argument | Description |
|---|---|
| `srv_ip`, `srv_port` | Address the NetCopy Server binds to |
| `chsum_srv_ip`, `chsum_srv_port` | Address of the Checksum Server |
| `file_id` | Integer ID; must match the one the client uses |
| `output_file` | Path where the received file is saved |

The server waits for one client, receives the file, checks it and exits.

### 3. NetCopy Client

```bash
python3 netcopy_cli.py <srv_ip> <srv_port> <chsum_srv_ip> <chsum_srv_port> <file_id> <input_file>
```

| Argument | Description |
|---|---|
| `srv_ip`, `srv_port` | Address of the NetCopy Server |
| `chsum_srv_ip`, `chsum_srv_port` | Address of the Checksum Server |
| `file_id` | Integer ID for this transfer |
| `input_file` | Path of the file to send |

### Example

```bash
# Terminal 1
python3 checksum_srv.py localhost 9000

# Terminal 2
python3 netcopy_srv.py localhost 8000 localhost 9000 1237671 received.txt

# Terminal 3
python3 netcopy_cli.py localhost 8000 localhost 9000 1237671 original.txt
```

Output in Terminal 2:

```
CSUM OK
```

If the received file does not match the stored checksum (or none was found), the server prints:

```
CSUM CORRUPTED
```

---

## Checksum Server protocol

All messages are plain text, with `|` as the field separator.

### Store a checksum (`BE`)

```
BE|<file_id>|<validity_seconds>|<checksum_length>|<checksum>
```

Example:

```
BE|1237671|60|12|abcdefabcdef
```

Stores a 12-byte checksum `abcdefabcdef` for file `1237671`, valid for 60 seconds.

**Response:** `OK`

### Get a checksum (`KI`)

```
KI|<file_id>
```

Example:

```
KI|1237671
```

**Response:** `<checksum_length>|<checksum>`, for example `12|abcdefabcdef`

If no valid checksum exists for that ID (never stored or expired), the response is:

```
0|
```

---

## Project structure

```
.
├── checksum_srv.py   # Checksum Server
├── netcopy_cli.py    # NetCopy Client
├── netcopy_srv.py    # NetCopy Server
└── README.md
```

---

## About

Built as a course assignment for **Telecommunication Networks** at Eötvös Loránd University (ELTE), Budapest.
