import uuid

sessions = {}   # token -> username
online = {}     # username -> socket

def create_session(username, conn):
    token = str(uuid.uuid4())
    sessions[token] = username
    online[username] = conn
    return token

def remove_session(token):
    username = sessions.pop(token, None)
    if username:
        online.pop(username, None)
