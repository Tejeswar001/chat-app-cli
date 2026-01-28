import socket
import threading
from datetime import datetime
from shared.protocol import encode, decode

HOST = "127.0.0.1"
PORT = 5000

# ANSI color codes
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

token = None
username = None
chat_mode = None  # {"type": "user" | "group", "name": "username or group_name"}

def receive(sock):
    global token, username
    while True:
        data = sock.recv(4096)
        if not data:
            break

        msg = decode(data)

        if msg["type"] == "SYSTEM" and msg["action"] == "login_success":
            token = msg["payload"]["token"]
            print(f"\n{Colors.CYAN}✓ Logged in successfully!{Colors.ENDC}")
            print(f"{Colors.CYAN}Type 'help' to see all commands{Colors.ENDC}\n")

        elif msg["type"] == "SYSTEM" and msg["action"] == "register_success":
            print(f"\n{Colors.CYAN}✓ Registration successful! You can now login.{Colors.ENDC}\n")
        elif msg["type"] == "SYSTEM" and msg["action"] == "register_failed":
            print(f"\n{Colors.RED}✗ Registration failed - username already exists{Colors.ENDC}\n")

        elif msg["type"] == "SYSTEM" and msg["action"] == "login_failed":
            print(f"\n{Colors.RED}✗ Login failed - invalid credentials{Colors.ENDC}\n")
        
        elif msg["type"] == "SYSTEM" and msg["action"] == "group_created":
            print(f"\n{Colors.CYAN}✓ Group '{msg['payload']['group_name']}' created successfully!{Colors.ENDC}\n")
        
        elif msg["type"] == "SYSTEM" and msg["action"] == "group_joined":
            print(f"\n{Colors.CYAN}✓ Joined group '{msg['payload']['group_name']}'!{Colors.ENDC}\n")
        
        elif msg["type"] == "SYSTEM" and msg["action"] == "group_left":
            print(f"\n{Colors.YELLOW}Left group '{msg['payload']['group_name']}'!{Colors.ENDC}\n")
        
        elif msg["type"] == "SYSTEM" and msg["action"] == "group_members":
            print(f"\n{Colors.CYAN}Members of '{msg['payload']['group_name']}':{Colors.ENDC}")
            for member in msg['payload']['members']:
                print(f"  • {member}")
            print()
        
        elif msg["type"] == "SYSTEM" and msg["action"] == "group_list":
            groups = msg['payload']['groups']
            if groups:
                print(f"\n{Colors.CYAN}Your Groups:{Colors.ENDC}")
                for group in groups:
                    print(f"  • {group}")
            else:
                print(f"\n{Colors.YELLOW}You are not in any groups{Colors.ENDC}")
            print()
        
        elif msg["type"] == "SYSTEM" and msg["action"] == "error":
            print(f"\n{Colors.RED}✗ Error: {msg['payload']['message']}{Colors.ENDC}\n")

        elif msg["type"] == "CHAT" and msg["action"] == "receive":
            timestamp = msg['payload'].get('timestamp', datetime.now().strftime('%H:%M:%S'))
            from_user = msg['payload']['from']
            message = msg['payload']['message']
            print(f"\n{Colors.CYAN}[{timestamp}]{Colors.ENDC} {Colors.BOLD}{from_user}:{Colors.ENDC} {message}")
            print_prompt()
        
        elif msg["type"] == "GROUP" and msg["action"] == "receive":
            timestamp = msg['payload'].get('timestamp', datetime.now().strftime('%H:%M:%S'))
            from_user = msg['payload']['from']
            group = msg['payload']['group']
            message = msg['payload']['message']
            print(f"\n{Colors.CYAN}[{timestamp}]{Colors.ENDC} {Colors.BLUE}[{group}]{Colors.ENDC} {Colors.BOLD}{from_user}:{Colors.ENDC} {message}")
            print_prompt()

        else:
            print(msg)

def print_prompt():
    """Print the current prompt based on mode"""
    global username, chat_mode
    if chat_mode:
        if chat_mode["type"] == "user":
            prompt = f"{Colors.CYAN}@{chat_mode['name']}{Colors.ENDC} > "
        else:
            prompt = f"{Colors.BLUE}#{chat_mode['name']}{Colors.ENDC} > "
    else:
        prompt = f"{Colors.YELLOW}{username or 'Guest'}{Colors.ENDC} > "
    print(prompt, end='', flush=True)

def print_help():
    print(f"\n{Colors.BOLD}Available Commands:{Colors.ENDC}")
    print(f"\n{Colors.UNDERLINE}Authentication:{Colors.ENDC}")
    print(f"  {Colors.CYAN}register{Colors.ENDC}              - Create a new account")
    print(f"  {Colors.CYAN}login{Colors.ENDC}                 - Login to your account")
    
    print(f"\n{Colors.UNDERLINE}Private Chat:{Colors.ENDC}")
    print(f"  {Colors.CYAN}send <user> <msg>{Colors.ENDC}    - Send a message to a user")
    print(f"  {Colors.CYAN}chat <user>{Colors.ENDC}          - Enter continuous chat with a user")
    
    print(f"\n{Colors.UNDERLINE}Group Chat:{Colors.ENDC}")
    print(f"  {Colors.CYAN}create <group>{Colors.ENDC}       - Create a new group")
    print(f"  {Colors.CYAN}join <group>{Colors.ENDC}         - Join an existing group")
    print(f"  {Colors.CYAN}leave <group>{Colors.ENDC}        - Leave a group")
    print(f"  {Colors.CYAN}gchat <group>{Colors.ENDC}        - Enter continuous group chat")
    print(f"  {Colors.CYAN}gsend <group> <msg>{Colors.ENDC}  - Send a message to a group")
    print(f"  {Colors.CYAN}groups{Colors.ENDC}                - List your groups")
    print(f"  {Colors.CYAN}members <group>{Colors.ENDC}      - List group members")
    
    print(f"\n{Colors.UNDERLINE}Continuous Chat Mode:{Colors.ENDC}")
    print(f"  {Colors.CYAN}/exit{Colors.ENDC}                 - Exit continuous chat mode")
    print(f"  {Colors.CYAN}Just type message{Colors.ENDC}    - Send message in current chat")
    
    print(f"\n{Colors.UNDERLINE}General:{Colors.ENDC}")
    print(f"  {Colors.CYAN}help{Colors.ENDC}                  - Show this help message")
    print(f"  {Colors.CYAN}quit{Colors.ENDC}                  - Exit the application\n")

def main():
    global token, username, chat_mode
    
    print(f"{Colors.BOLD}{Colors.HEADER}")
    print("╔═══════════════════════════════════════╗")
    print("║     Chat Application v2.0             ║")
    print("║  Now with Groups & Continuous Chat!   ║")
    print("╚═══════════════════════════════════════╝")
    print(f"{Colors.ENDC}")
    
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect((HOST, PORT))
        print(f"{Colors.GREEN}✓ Connected to server{Colors.ENDC}\n")
    except Exception as e:
        print(f"{Colors.RED}✗ Failed to connect to server: {e}{Colors.ENDC}")
        return

    threading.Thread(target=receive, args=(sock,), daemon=True).start()
    
    print_help()

    while True:
        try:
            if chat_mode:
                # Continuous chat mode
                if chat_mode["type"] == "user":
                    prompt = f"{Colors.CYAN}@{chat_mode['name']}{Colors.ENDC} > "
                else:
                    prompt = f"{Colors.BLUE}#{chat_mode['name']}{Colors.ENDC} > "
            else:
                prompt = f"{Colors.YELLOW}{username or 'Guest'}{Colors.ENDC} > "
            
            cmd = input(prompt).strip()
            
            if not cmd:
                continue
            
            # Handle continuous chat mode
            if chat_mode:
                if cmd == "/exit":
                    chat_mode = None
                    print(f"{Colors.YELLOW}Exited continuous chat mode{Colors.ENDC}")
                    continue
                
                # Send message in current chat
                if chat_mode["type"] == "user":
                    sock.sendall(encode({
                        "type": "CHAT",
                        "action": "send",
                        "token": token,
                        "payload": {"to": chat_mode["name"], "message": cmd}
                    }))
                    timestamp = datetime.now().strftime('%H:%M:%S')
                    print(f"{Colors.CYAN}[{timestamp}]{Colors.ENDC} {Colors.GREEN}You:{Colors.ENDC} {cmd}")
                else:  # group
                    sock.sendall(encode({
                        "type": "GROUP",
                        "action": "send",
                        "token": token,
                        "payload": {"group_name": chat_mode["name"], "message": cmd}
                    }))
                    timestamp = datetime.now().strftime('%H:%M:%S')
                    print(f"{Colors.CYAN}[{timestamp}]{Colors.ENDC} {Colors.GREEN}You:{Colors.ENDC} {cmd}")
                continue

            # Regular command mode
            if cmd == "register":
                u = input(f"{Colors.CYAN}Username: {Colors.ENDC}").strip()
                p = input(f"{Colors.CYAN}Password: {Colors.ENDC}").strip()
                if u and p:
                    sock.sendall(encode({
                        "type": "AUTH",
                        "action": "register",
                        "payload": {"username": u, "password": p}
                    }))
                else:
                    print(f"{Colors.RED}✗ Username and password cannot be empty{Colors.ENDC}")

            elif cmd == "login":
                u = input(f"{Colors.CYAN}Username: {Colors.ENDC}").strip()
                p = input(f"{Colors.CYAN}Password: {Colors.ENDC}").strip()
                if u and p:
                    username = u
                    sock.sendall(encode({
                        "type": "AUTH",
                        "action": "login",
                        "payload": {"username": u, "password": p}
                    }))
                else:
                    print(f"{Colors.RED}✗ Username and password cannot be empty{Colors.ENDC}")

            elif cmd.startswith("send "):
                if not token:
                    print(f"{Colors.RED}✗ Please login first{Colors.ENDC}")
                    continue

                parts = cmd.split(" ", 2)
                if len(parts) < 3:
                    print(f"{Colors.RED}✗ Usage: send <username> <message>{Colors.ENDC}")
                    continue
                    
                _, to, msg = parts
                sock.sendall(encode({
                    "type": "CHAT",
                    "action": "send",
                    "token": token,
                    "payload": {"to": to, "message": msg}
                }))
                timestamp = datetime.now().strftime('%H:%M:%S')
                print(f"{Colors.CYAN}[{timestamp}]{Colors.ENDC} {Colors.GREEN}You → {to}:{Colors.ENDC} {msg}")
            
            elif cmd.startswith("chat "):
                if not token:
                    print(f"{Colors.RED}✗ Please login first{Colors.ENDC}")
                    continue
                
                parts = cmd.split(" ", 1)
                if len(parts) < 2:
                    print(f"{Colors.RED}✗ Usage: chat <username>{Colors.ENDC}")
                    continue
                
                chat_user = parts[1].strip()
                chat_mode = {"type": "user", "name": chat_user}
                print(f"{Colors.GREEN}Entered chat with {chat_user}. Type /exit to leave.{Colors.ENDC}")
            
            elif cmd.startswith("create "):
                if not token:
                    print(f"{Colors.RED}✗ Please login first{Colors.ENDC}")
                    continue
                
                parts = cmd.split(" ", 1)
                if len(parts) < 2:
                    print(f"{Colors.RED}✗ Usage: create <group_name>{Colors.ENDC}")
                    continue
                
                group_name = parts[1].strip()
                sock.sendall(encode({
                    "type": "GROUP",
                    "action": "create",
                    "token": token,
                    "payload": {"group_name": group_name}
                }))
            
            elif cmd.startswith("join "):
                if not token:
                    print(f"{Colors.RED}✗ Please login first{Colors.ENDC}")
                    continue
                
                parts = cmd.split(" ", 1)
                if len(parts) < 2:
                    print(f"{Colors.RED}✗ Usage: join <group_name>{Colors.ENDC}")
                    continue
                
                group_name = parts[1].strip()
                sock.sendall(encode({
                    "type": "GROUP",
                    "action": "join",
                    "token": token,
                    "payload": {"group_name": group_name}
                }))
            
            elif cmd.startswith("leave "):
                if not token:
                    print(f"{Colors.RED}✗ Please login first{Colors.ENDC}")
                    continue
                
                parts = cmd.split(" ", 1)
                if len(parts) < 2:
                    print(f"{Colors.RED}✗ Usage: leave <group_name>{Colors.ENDC}")
                    continue
                
                group_name = parts[1].strip()
                sock.sendall(encode({
                    "type": "GROUP",
                    "action": "leave",
                    "token": token,
                    "payload": {"group_name": group_name}
                }))
            
            elif cmd.startswith("gchat "):
                if not token:
                    print(f"{Colors.RED}✗ Please login first{Colors.ENDC}")
                    continue
                
                parts = cmd.split(" ", 1)
                if len(parts) < 2:
                    print(f"{Colors.RED}✗ Usage: gchat <group_name>{Colors.ENDC}")
                    continue
                
                group_name = parts[1].strip()
                chat_mode = {"type": "group", "name": group_name}
                print(f"{Colors.GREEN}Entered group chat: {group_name}. Type /exit to leave.{Colors.ENDC}")
            
            elif cmd.startswith("gsend "):
                if not token:
                    print(f"{Colors.RED}✗ Please login first{Colors.ENDC}")
                    continue
                
                parts = cmd.split(" ", 2)
                if len(parts) < 3:
                    print(f"{Colors.RED}✗ Usage: gsend <group_name> <message>{Colors.ENDC}")
                    continue
                
                _, group_name, msg = parts
                sock.sendall(encode({
                    "type": "GROUP",
                    "action": "send",
                    "token": token,
                    "payload": {"group_name": group_name, "message": msg}
                }))
                timestamp = datetime.now().strftime('%H:%M:%S')
                print(f"{Colors.CYAN}[{timestamp}]{Colors.ENDC} {Colors.GREEN}You → #{group_name}:{Colors.ENDC} {msg}")
            
            elif cmd == "groups":
                if not token:
                    print(f"{Colors.RED}✗ Please login first{Colors.ENDC}")
                    continue
                
                sock.sendall(encode({
                    "type": "GROUP",
                    "action": "list",
                    "token": token,
                    "payload": {}
                }))
            
            elif cmd.startswith("members "):
                if not token:
                    print(f"{Colors.RED}✗ Please login first{Colors.ENDC}")
                    continue
                
                parts = cmd.split(" ", 1)
                if len(parts) < 2:
                    print(f"{Colors.RED}✗ Usage: members <group_name>{Colors.ENDC}")
                    continue
                
                group_name = parts[1].strip()
                sock.sendall(encode({
                    "type": "GROUP",
                    "action": "members",
                    "token": token,
                    "payload": {"group_name": group_name}
                }))
            
            elif cmd == "help":
                print_help()
            
            elif cmd == "quit" or cmd == "exit":
                print(f"{Colors.YELLOW}Goodbye!{Colors.ENDC}")
                break
            
            else:
                print(f"{Colors.RED}✗ Unknown command. Type 'help' for available commands.{Colors.ENDC}")
        
        except KeyboardInterrupt:
            print(f"\n{Colors.YELLOW}Goodbye!{Colors.ENDC}")
            break
        except Exception as e:
            print(f"{Colors.RED}✗ Error: {e}{Colors.ENDC}")

if __name__ == "__main__":
    main()
