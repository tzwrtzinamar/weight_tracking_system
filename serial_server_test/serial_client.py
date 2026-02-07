import socket
import json

while True:
    sock = socket.socket()
    sock.connect(('localhost', 5000))
    sock.sendall(b"GET_WEIGHT")
    data = sock.recv(1024)
    result = json.loads(data)
    print(f"Weight: {result} kg")
    sock.close()