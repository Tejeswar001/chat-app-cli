import socket
import threading
from datetime import datetime

from auth import register, login
from session import create_session, remove_session, sessions, online
from router import send_private
from groups import create_group, join_group, leave_group, send_to_group, get_group_members, list_user_groups
from history import add_group_message, get_conversation_history, get_group_history, save_all_histories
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

                if msg["action"] == "send":
                    success = send_private(
                        sender,
                        msg["payload"]["to"],
                        msg["payload"]["message"],
                        online
                    )
                    if not success:
                        conn.sendall(encode({
                            "type": "SYSTEM",
                            "action": "error",
                            "payload": {"message": f"User {msg['payload']['to']} is not online"}
                        }))
                
                elif msg["action"] == "history":
                    history = get_conversation_history(sender, msg["payload"]["with_user"])
                    conn.sendall(encode({
                        "type": "SYSTEM",
                        "action": "history",
                        "payload": {"history": history}
                    }))

            elif msg["type"] == "GROUP":
                token = msg.get("token")
                sender = sessions.get(token)

                if not sender:
                    conn.sendall(encode({
                        "type": "SYSTEM",
                        "action": "error",
                        "payload": {"message": "Unauthorized. Please login again."}
                    }))
                    continue

                if msg["action"] == "create":
                    group_name = msg["payload"]["group_name"]
                    success = create_group(group_name, sender)
                    conn.sendall(encode({
                        "type": "SYSTEM",
                        "action": "group_created" if success else "group_create_failed",
                        "payload": {"group_name": group_name}
                    }))

                elif msg["action"] == "join":
                    group_name = msg["payload"]["group_name"]
                    success = join_group(group_name, sender)
                    conn.sendall(encode({
                        "type": "SYSTEM",
                        "action": "group_joined" if success else "group_join_failed",
                        "payload": {"group_name": group_name}
                    }))

                elif msg["action"] == "leave":
                    group_name = msg["payload"]["group_name"]
                    success = leave_group(group_name, sender)
                    conn.sendall(encode({
                        "type": "SYSTEM",
                        "action": "group_left" if success else "group_leave_failed",
                        "payload": {"group_name": group_name}
                    }))

                elif msg["action"] == "send":
                    group_name = msg["payload"]["group_name"]
                    message = msg["payload"]["message"]
                    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    
                    # Add to history
                    add_group_message(group_name, sender, message, timestamp)
                    
                    # Send to group
                    success, info = send_to_group(group_name, sender, message, timestamp[:8], online)
                    if not success:
                        conn.sendall(encode({
                            "type": "SYSTEM",
                            "action": "error",
                            "payload": {"message": info}
                        }))

                elif msg["action"] == "members":
                    group_name = msg["payload"]["group_name"]
                    members = get_group_members(group_name)
                    conn.sendall(encode({
                        "type": "SYSTEM",
                        "action": "group_members",
                        "payload": {"group_name": group_name, "members": members}
                    }))

                elif msg["action"] == "list":
                    groups = list_user_groups(sender)
                    conn.sendall(encode({
                        "type": "SYSTEM",
                        "action": "group_list",
                        "payload": {"groups": groups}
                    }))

                elif msg["action"] == "history":
                    group_name = msg["payload"]["group_name"]
                    history = get_group_history(group_name)
                    conn.sendall(encode({
                        "type": "SYSTEM",
                        "action": "group_history",
                        "payload": {"group_name": group_name, "history": history}
                    }))


    finally:
        if token:
            remove_session(token)
        conn.close()
        # Save all histories when client disconnects
        save_all_histories()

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
