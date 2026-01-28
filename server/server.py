import socket
import threading

from auth import register, login
from session import create_session, remove_session, sessions, online
from router import send_private
from shared.protocol import decode, encode

HOST = "0.0.0.0"
PORT = 5000

def handle_client(conn):
    token = None
    try:
        while True:
            data = conn.recv(4096)
            if not data:
                break

            msg = decode(data)

            if msg["type"] == "AUTH":
                if msg["action"] == "register":
                    ok = register(**msg["payload"])
                    conn.sendall(encode({
                        "type": "SYSTEM",
                        "action": "register_success" if ok else "register_failed"
                    }))

                elif msg["action"] == "login":
                    ok = login(**msg["payload"])
                    if ok:
                        token = create_session(msg["payload"]["username"], conn)
                        conn.sendall(encode({
                            "type": "SYSTEM",
                            "action": "login_success",
                            "payload": {"token": token}
                        }))
                    else:
                        conn.sendall(encode({
                            "type": "SYSTEM",
                            "action": "login_failed"
                        }))

            elif msg["type"] == "CHAT":
                token = msg.get("token")
                sender = sessions.get(token)

                if not sender:
                    conn.sendall(encode({
                        "type": "SYSTEM",
                        "action": "error",
                        "payload": {"message": "Unauthorized. Please login again."}
                    }))
                    continue

                send_private(
                    sender,
                    msg["payload"]["to"],
                    msg["payload"]["message"],
                    online
                )


    finally:
        if token:
            remove_session(token)
        conn.close()

def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen()
    print(f"[SERVER] Listening on {PORT}")

    while True:
        conn, _ = server.accept()
        threading.Thread(target=handle_client, args=(conn,), daemon=True).start()

if __name__ == "__main__":
    main()
