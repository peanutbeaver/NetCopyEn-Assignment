import socket
import sys
import hashlib

# Usage: python3 netcopy_srv.py <srv_ip> <srv_port> <chsum_srv_ip> <chsum_srv_port> <file id> <file path>
if len(sys.argv) != 7:
    print("Usage: python3 netcopy_srv.py <srv_ip> <srv_port> <chsum_srv_ip> <chsum_srv_port> <file id> <file path>")
    sys.exit(1)

srv_ip = sys.argv[1]
srv_port = int(sys.argv[2])
chsum_ip = sys.argv[3]
chsum_port = int(sys.argv[4])
file_id = int(sys.argv[5])
file_path = sys.argv[6]

md5 = hashlib.md5()

# 1. Bind and wait for one client
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind((srv_ip, srv_port))
server.listen(1)

client, addr = server.accept()

# 2. Receive the bytes sequentially and write them to the file
with open(file_path, 'wb') as f:
    while True:
        data = client.recv(1024)
        if not data:  # end-of-file: the client closed the connection
            break
        f.write(data)
        md5.update(data)

client.close()
server.close()

my_checksum = md5.hexdigest()

# 3. Ask the Checksum server for the checksum of this file id
chsum_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
chsum_sock.connect((chsum_ip, chsum_port))
chsum_sock.sendall(('KI|' + str(file_id)).encode())
reply = chsum_sock.recv(1024).decode()  # <length>|<checksum>  or  0|
chsum_sock.close()

length, received_checksum = reply.split('|', 1)

# 4. Compare and print the result
if int(length) > 0 and received_checksum == my_checksum:
    print("CSUM OK")
else:
    print("CSUM CORRUPTED")
