from datetime import datetime
import os
import json

# Data structure: chat_history = {
#     "user1:user2": [{"from": "user1", "to": "user2", "message": "...", "timestamp": "..."}],
# }
chat_history = {}

# Data structure: group_history = {
#     "group_name": [{"from": "user", "message": "...", "timestamp": "..."}],
# }
group_history = {}

HISTORY_DIR = "chat_history"

def init_history():
    """Initialize the chat history directory"""
    if not os.path.exists(HISTORY_DIR):
        os.makedirs(HISTORY_DIR)

def get_conversation_key(user1, user2):
    """Generate a consistent key for two users regardless of order"""
    return ":".join(sorted([user1, user2]))

def add_message(from_user, to_user, message, timestamp=None):
    """Add a message to chat history"""
    if timestamp is None:
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    key = get_conversation_key(from_user, to_user)
    
    if key not in chat_history:
        chat_history[key] = []
    
    chat_history[key].append({
        "from": from_user,
        "to": to_user,
        "message": message,
        "timestamp": timestamp
    })
    
    # Save to file
    save_conversation_to_file(key)

def add_group_message(group_name, from_user, message, timestamp=None):
    """Add a message to group chat history"""
    if timestamp is None:
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    if group_name not in group_history:
        group_history[group_name] = []
    
    group_history[group_name].append({
        "from": from_user,
        "message": message,
        "timestamp": timestamp
    })
    
    # Save to file
    save_group_to_file(group_name)

def get_conversation_history(user1, user2):
    """Get chat history between two users"""
    key = get_conversation_key(user1, user2)
    return chat_history.get(key, [])

def get_group_history(group_name):
    """Get chat history for a group"""
    return group_history.get(group_name, [])

def save_conversation_to_file(conversation_key):
    """Save a conversation to a text file"""
    init_history()
    filename = os.path.join(HISTORY_DIR, f"{conversation_key}.txt")
    
    with open(filename, 'w') as f:
        f.write(f"Chat History: {conversation_key.replace(':', ' and ')}\n")
        f.write("=" * 60 + "\n\n")
        
        for msg in chat_history.get(conversation_key, []):
            f.write(f"[{msg['timestamp']}] {msg['from']} -> {msg['to']}\n")
            f.write(f"  {msg['message']}\n\n")

def save_group_to_file(group_name):
    """Save a group conversation to a text file"""
    init_history()
    filename = os.path.join(HISTORY_DIR, f"group_{group_name}.txt")
    
    with open(filename, 'w') as f:
        f.write(f"Group Chat History: {group_name}\n")
        f.write("=" * 60 + "\n\n")
        
        for msg in group_history.get(group_name, []):
            f.write(f"[{msg['timestamp']}] {msg['from']}\n")
            f.write(f"  {msg['message']}\n\n")

def save_all_histories():
    """Save all conversations to files"""
    init_history()
    for key in chat_history:
        save_conversation_to_file(key)
    for group_name in group_history:
        save_group_to_file(group_name)
