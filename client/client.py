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

def receive(sock):
    global token, username
    while True:
        data = sock.recv(4096)
        if not data:
            break

        msg = decode(data)

        if msg["type"] == "SYSTEM" and msg["action"] == "login_success":
            token = msg["payload"]["token"]
            print(f"\n{Colors.GREEN}✓ Logged in successfully!{Colors.ENDC}")
            print(f"{Colors.CYAN}Commands: send <username> <message> | help | quit{Colors.ENDC}\n")

        elif msg["type"] == "SYSTEM" and msg["action"] == "register_success":
            print(f"\n{Colors.GREEN}✓ Registration successful! You can now login.{Colors.ENDC}\n")

        elif msg["type"] == "SYSTEM" and msg["action"] == "register_failed":
            print(f"\n{Colors.RED}✗ Registration failed - username already exists{Colors.ENDC}\n")

        elif msg["type"] == "SYSTEM" and msg["action"] == "login_failed":
            print(f"\n{Colors.RED}✗ Login failed - invalid credentials{Colors.ENDC}\n")

        elif msg["type"] == "CHAT" and msg["action"] == "receive":
            timestamp = msg['payload'].get('timestamp', datetime.now().strftime('%H:%M:%S'))
            from_user = msg['payload']['from']
            message = msg['payload']['message']
            print(f"\n{Colors.CYAN}[{timestamp}]{Colors.ENDC} {Colors.BOLD}{from_user}:{Colors.ENDC} {message}")
            print(f"{Colors.YELLOW}{username or 'You'}{Colors.ENDC} > ", end='', flush=True)

        else:
            print(msg)

def print_help():
    print(f"\n{Colors.BOLD}Available Commands:{Colors.ENDC}")
    print(f"  {Colors.CYAN}register{Colors.ENDC}              - Create a new account")
    print(f"  {Colors.CYAN}login{Colors.ENDC}                 - Login to your account")
    print(f"  {Colors.CYAN}send <user> <msg>{Colors.ENDC}    - Send a message to a user")
    print(f"  {Colors.CYAN}help{Colors.ENDC}                  - Show this help message")
    print(f"  {Colors.CYAN}quit{Colors.ENDC}                  - Exit the application\n")

def main():
    global token, username
    
    print(f"{Colors.BOLD}{Colors.HEADER}")
    print("╔═══════════════════════════════════════╗")
    print("║        Chat Application v1.0          ║")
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
            prompt = f"{Colors.YELLOW}{username or 'Guest'}{Colors.ENDC} > "
            cmd = input(prompt).strip()
            
            if not cmd:
                continue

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

            elif cmd.startswith("send"):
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
