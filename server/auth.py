import hashlib

users = {}  # username -> password_hash

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def register(username, password):
    if username in users:
        return False
    users[username] = hash_password(password)
    return True

def login(username, password):
    if username not in users:
        return False
    return users[username] == hash_password(password)
