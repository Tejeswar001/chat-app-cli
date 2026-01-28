import json

def encode(msg: dict) -> bytes:
    return (json.dumps(msg) + "\n").encode()

def decode(data: bytes) -> dict:
    return json.loads(data.decode())
