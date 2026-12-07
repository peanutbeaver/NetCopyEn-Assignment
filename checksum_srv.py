import socket
import select
import sys
import time

# Usage: python3 checksum_srv.py <ip> <port>
if len(sys.argv) != 3:
    print("Usage: python3 checksum_srv.py <ip> <port>")
    sys.exit(1)

ip = sys.argv[1]
port = int(sys.argv[2])

# file_id -> (expires_at, checksum_length, checksum)
storage = {}


def remove_expired():
    now = time.time()
    for file_id in list(storage.keys()):
        if storage[file_id][0] < now:
            del storage[file_id]


def handle_message(msg):
    remove_expired()
    parts = msg.split('|')

    # BE|<file id>|<validity sec>|<checksum length>|<checksum bytes>
    if parts[0] == 'BE' and len(parts) >= 5:
        file_id = parts[1]
        validity = int(parts[2])
        length = int(parts[3])
        checksum = '|'.join(parts[4:])  # in case the checksum itself contains '|'
        storage[file_id] = (time.time() + validity, length, checksum)
        return 'OK'

    # KI|<file id>
    if parts[0] == 'KI' and len(parts) >= 2:
        file_id = parts[1]
        if file_id in storage:
            _, length, checksum = storage[file_id]
            return str(length) + '|' + checksum
        return '0|'

    return 'ERROR'


server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind((ip, port))
server.listen(5)

inputs = [server]

# Endless loop, select() lets us serve several clients at the same time
while True:
    readable, _, _ = select.select(inputs, [], [])
    for s in readable:
        if s is server:
            client, addr = server.accept()
            inputs.append(client)
        else:
            data = s.recv(1024)
            if not data:
                # client closed the connection
                inputs.remove(s)
                s.close()
                continue
            reply = handle_message(data.decode().strip())
            s.sendall(reply.encode())
