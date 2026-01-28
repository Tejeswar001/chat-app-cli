from datetime import datetime
from shared.protocol import encode

def send_private(sender, to_user, message, online):
    if to_user not in online:
        return False

    timestamp = datetime.now().strftime('%H:%M:%S')
    payload = {
        "type": "CHAT",
        "action": "receive",
        "payload": {
            "from": sender,
            "message": message,
            "timestamp": timestamp
        }
    }
    online[to_user].sendall(encode(payload))
    return True
