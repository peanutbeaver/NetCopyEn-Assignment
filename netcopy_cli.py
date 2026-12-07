import socket
import sys
import hashlib

# Usage: python3 netcopy_cli.py <srv_ip> <srv_port> <chsum_srv_ip> <chsum_srv_port> <file id> <file path>
if len(sys.argv) != 7:
    print("Usage: python3 netcopy_cli.py <srv_ip> <srv_port> <chsum_srv_ip> <chsum_srv_port> <file id> <file path>")
    sys.exit(1)

srv_ip = sys.argv[1]
srv_port = int(sys.argv[2])
chsum_ip = sys.argv[3]
chsum_port = int(sys.argv[4])
file_id = int(sys.argv[5])
file_path = sys.argv[6]

md5 = hashlib.md5()

# 1. Connect to the netcopy server and send the file bytes sequentially
netcopy_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
netcopy_sock.connect((srv_ip, srv_port))

with open(file_path, 'rb') as f:
    while True:
        chunk = f.read(1024)
        if not chunk:
            break
        netcopy_sock.sendall(chunk)
        md5.update(chunk)  # checksum is calculated during the transfer

checksum = md5.hexdigest()

# 2. Upload the checksum to the Checksum server (validity: 60 sec)
chsum_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
chsum_sock.connect((chsum_ip, chsum_port))
msg = 'BE|' + str(file_id) + '|60|' + str(len(checksum)) + '|' + checksum
chsum_sock.sendall(msg.encode())
reply = chsum_sock.recv(1024).decode()  # expected: OK
chsum_sock.close()

# 3. Close the netcopy connection -> the server receives end-of-file.
#    This is done after the checksum upload, so the checksum is
#    guaranteed to be stored when the server asks for it.
netcopy_sock.close()
