import socket
import threading
from shared.protocol import encode, decode

HOST = "127.0.0.1"
PORT = 5000

token = None

def receive(sock):
    while True:
        data = sock.recv(4096)
        if data:
            print(decode(data))

def main():
    global token
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((HOST, PORT))

    threading.Thread(target=receive, args=(sock,), daemon=True).start()

    while True:
        cmd = input("> ")

        if cmd == "register":
            u = input("username: ")
            p = input("password: ")
            sock.sendall(encode({
                "type": "AUTH",
                "action": "register",
                "payload": {"username": u, "password": p}
            }))

        elif cmd == "login":
            u = input("username: ")
            p = input("password: ")
            sock.sendall(encode({
                "type": "AUTH",
                "action": "login",
                "payload": {"username": u, "password": p}
            }))

        elif cmd.startswith("send"):
            _, to, msg = cmd.split(" ", 2)
            sock.sendall(encode({
                "type": "CHAT",
                "action": "send",
                "token": token,
                "payload": {"to": to, "message": msg}
            }))

if __name__ == "__main__":
    main()
