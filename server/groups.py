from datetime import datetime
from shared.protocol import encode

# Data structure: groups = {
#     "group_name": {
#         "members": set(["user1", "user2", "user3"]),
#         "admin": "user1"
#     }
# }
groups = {}

def create_group(group_name, admin):
    """Create a new group"""
    if group_name in groups:
        return False
    
    groups[group_name] = {
        "members": {admin},
        "admin": admin
    }
    return True

def join_group(group_name, username):
    """Add a user to a group"""
    if group_name not in groups:
        return False
    
    groups[group_name]["members"].add(username)
    return True

def leave_group(group_name, username):
    """Remove a user from a group"""
    if group_name not in groups:
        return False
    
    if username in groups[group_name]["members"]:
        groups[group_name]["members"].remove(username)
        
        # If group is empty, delete it
        if not groups[group_name]["members"]:
            del groups[group_name]
        # If admin left, assign new admin
        elif username == groups[group_name]["admin"] and groups[group_name]["members"]:
            groups[group_name]["admin"] = list(groups[group_name]["members"])[0]
        
        return True
    return False

def is_member(group_name, username):
    """Check if user is a member of the group"""
    if group_name not in groups:
        return False
    return username in groups[group_name]["members"]

def get_group_members(group_name):
    """Get all members of a group"""
    if group_name not in groups:
        return []
    return list(groups[group_name]["members"])

def list_user_groups(username):
    """List all groups a user is a member of"""
    user_groups = []
    for group_name, group_data in groups.items():
        if username in group_data["members"]:
            user_groups.append(group_name)
    return user_groups

def send_to_group(group_name, sender, message, timestamp, online):
    """Send a message to all group members"""
    if group_name not in groups:
        return False, "Group does not exist"
    
    if sender not in groups[group_name]["members"]:
        return False, "You are not a member of this group"
    
    members = groups[group_name]["members"]
    sent_count = 0
    
    for member in members:
        if member != sender and member in online:
            try:
                payload = {
                    "type": "GROUP",
                    "action": "receive",
                    "payload": {
                        "group": group_name,
                        "from": sender,
                        "message": message,
                        "timestamp": timestamp
                    }
                }
                online[member].sendall(encode(payload))
                sent_count += 1
            except:
                pass
    
    return True, f"Message sent to {sent_count} members"
