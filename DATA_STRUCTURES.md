# Chat Application - Data Structures Documentation

## Overview

This document describes all the data structures used in the chat application, their purpose, and their relationships.

---

## Server-Side Data Structures

### 1. Authentication Module (`auth.py`)

#### `users` Dictionary

- **Type**: `dict[str, str]`
- **Purpose**: Store user credentials
- **Structure**:
  ```python
  {
      "username": "hashed_password_sha256"
  }
  ```
- **Example**:
  ```python
  {
      "alice": "5e884898da28047151d0e56f8dc6292773603d0d6aabbdd62a11ef721d1542d8",
      "bob": "2c26b46b68ffc68ff99b453c1d30413413422d706483bfa0f98a5e886266e7ae"
  }
  ```

---

### 2. Session Module (`session.py`)

#### `sessions` Dictionary

- **Type**: `dict[str, str]`
- **Purpose**: Map authentication tokens to usernames
- **Structure**:
  ```python
  {
      "token_uuid": "username"
  }
  ```
- **Example**:
  ```python
  {
      "a1b2c3d4-e5f6-7890-abcd-ef1234567890": "alice",
      "f1e2d3c4-b5a6-9870-dcba-fe0987654321": "bob"
  }
  ```

#### `online` Dictionary

- **Type**: `dict[str, socket.socket]`
- **Purpose**: Track online users and their socket connections
- **Structure**:
  ```python
  {
      "username": socket_connection_object
  }
  ```
- **Example**:
  ```python
  {
      "alice": <socket.socket object at 0x7f8b8c0a1234>,
      "bob": <socket.socket object at 0x7f8b8c0a5678>
  }
  ```

---

### 3. History Module (`history.py`)

#### `chat_history` Dictionary

- **Type**: `dict[str, list[dict]]`
- **Purpose**: Store all one-to-one chat messages
- **Key Format**: Sorted usernames joined by colon (e.g., "alice:bob")
- **Structure**:
  ```python
  {
      "user1:user2": [
          {
              "from": "sender_username",
              "to": "recipient_username",
              "message": "message_text",
              "timestamp": "YYYY-MM-DD HH:MM:SS"
          }
      ]
  }
  ```
- **Example**:
  ```python
  {
      "alice:bob": [
          {
              "from": "alice",
              "to": "bob",
              "message": "Hello Bob!",
              "timestamp": "2026-01-28 14:30:15"
          },
          {
              "from": "bob",
              "to": "alice",
              "message": "Hi Alice!",
              "timestamp": "2026-01-28 14:30:22"
          }
      ]
  }
  ```

#### `group_history` Dictionary

- **Type**: `dict[str, list[dict]]`
- **Purpose**: Store all group chat messages
- **Structure**:
  ```python
  {
      "group_name": [
          {
              "from": "sender_username",
              "message": "message_text",
              "timestamp": "YYYY-MM-DD HH:MM:SS"
          }
      ]
  }
  ```
- **Example**:
  ```python
  {
      "developers": [
          {
              "from": "alice",
              "message": "Good morning team!",
              "timestamp": "2026-01-28 09:00:00"
          },
          {
              "from": "bob",
              "message": "Morning!",
              "timestamp": "2026-01-28 09:01:15"
          }
      ]
  }
  ```

---

### 4. Groups Module (`groups.py`)

#### `groups` Dictionary

- **Type**: `dict[str, dict]`
- **Purpose**: Store group information and memberships
- **Structure**:
  ```python
  {
      "group_name": {
          "members": set(["username1", "username2", ...]),
          "admin": "admin_username"
      }
  }
  ```
- **Example**:
  ```python
  {
      "developers": {
          "members": {"alice", "bob", "charlie"},
          "admin": "alice"
      },
      "project-team": {
          "members": {"bob", "david"},
          "admin": "bob"
      }
  }
  ```

---

## Shared Data Structures

### 5. Protocol Module (`shared/protocol.py`)

#### Message Types

All messages are JSON objects encoded as bytes with a newline delimiter.

#### Authentication Messages (AUTH)

- **Register Request**:

  ```python
  {
      "type": "AUTH",
      "action": "register",
      "payload": {
          "username": "string",
          "password": "string"
      }
  }
  ```

- **Login Request**:
  ```python
  {
      "type": "AUTH",
      "action": "login",
      "payload": {
          "username": "string",
          "password": "string"
      }
  }
  ```

#### Chat Messages (CHAT)

- **Send Private Message**:

  ```python
  {
      "type": "CHAT",
      "action": "send",
      "token": "auth_token",
      "payload": {
          "to": "recipient_username",
          "message": "message_text"
      }
  }
  ```

- **Receive Private Message**:

  ```python
  {
      "type": "CHAT",
      "action": "receive",
      "payload": {
          "from": "sender_username",
          "message": "message_text",
          "timestamp": "HH:MM:SS"
      }
  }
  ```

- **Get Chat History**:
  ```python
  {
      "type": "CHAT",
      "action": "history",
      "token": "auth_token",
      "payload": {
          "with_user": "username"
      }
  }
  ```

#### Group Messages (GROUP)

- **Create Group**:

  ```python
  {
      "type": "GROUP",
      "action": "create",
      "token": "auth_token",
      "payload": {
          "group_name": "string"
      }
  }
  ```

- **Join Group**:

  ```python
  {
      "type": "GROUP",
      "action": "join",
      "token": "auth_token",
      "payload": {
          "group_name": "string"
      }
  }
  ```

- **Leave Group**:

  ```python
  {
      "type": "GROUP",
      "action": "leave",
      "token": "auth_token",
      "payload": {
          "group_name": "string"
      }
  }
  ```

- **Send Group Message**:

  ```python
  {
      "type": "GROUP",
      "action": "send",
      "token": "auth_token",
      "payload": {
          "group_name": "string",
          "message": "message_text"
      }
  }
  ```

- **Receive Group Message**:

  ```python
  {
      "type": "GROUP",
      "action": "receive",
      "payload": {
          "group": "group_name",
          "from": "sender_username",
          "message": "message_text",
          "timestamp": "HH:MM:SS"
      }
  }
  ```

- **List Groups**:

  ```python
  {
      "type": "GROUP",
      "action": "list",
      "token": "auth_token",
      "payload": {}
  }
  ```

- **Get Group Members**:

  ```python
  {
      "type": "GROUP",
      "action": "members",
      "token": "auth_token",
      "payload": {
          "group_name": "string"
      }
  }
  ```

- **Get Group History**:
  ```python
  {
      "type": "GROUP",
      "action": "history",
      "token": "auth_token",
      "payload": {
          "group_name": "string"
      }
  }
  ```

#### System Messages (SYSTEM)

- **Response Messages**:
  ```python
  {
      "type": "SYSTEM",
      "action": "register_success" | "register_failed" |
                "login_success" | "login_failed" |
                "group_created" | "group_create_failed" |
                "group_joined" | "group_join_failed" |
                "group_left" | "group_leave_failed" |
                "error" | "history" | "group_history" |
                "group_members" | "group_list",
      "payload": {
          // Action-specific data
      }
  }
  ```

---

## Client-Side Data Structures

### 6. Client Module (`client/client.py`)

#### Global Variables

- **`token`**: `str | None` - Current authentication token
- **`username`**: `str | None` - Current logged-in username
- **`chat_mode`**: `dict | None` - Active chat session info
  ```python
  {
      "type": "user" | "group",
      "name": "username or group_name"
  }
  ```

---

## File Storage

### Chat History Files

- **Location**: `chat_history/` directory
- **Format**: Plain text (.txt)
- **Naming Convention**:
  - One-to-one: `user1:user2.txt`
  - Groups: `group_groupname.txt`

#### Example File Content (One-to-One):

```
Chat History: alice and bob
============================================================

[2026-01-28 14:30:15] alice -> bob
  Hello Bob!

[2026-01-28 14:30:22] bob -> alice
  Hi Alice!
```

#### Example File Content (Group):

```
Group Chat History: developers
============================================================

[2026-01-28 09:00:00] alice
  Good morning team!

[2026-01-28 09:01:15] bob
  Morning!
```

---

## Data Flow

### 1. User Registration

```
Client → Server: AUTH/register
Server: Add to users dict
Server → Client: SYSTEM/register_success
```

### 2. User Login

```
Client → Server: AUTH/login
Server: Verify credentials, create session
Server: Add to sessions and online dicts
Server → Client: SYSTEM/login_success with token
```

### 3. Private Message

```
Client → Server: CHAT/send
Server: Validate token, lookup sender in sessions
Server: Add to chat_history, save to file
Server → Recipient: CHAT/receive
```

### 4. Group Message

```
Client → Server: GROUP/send
Server: Validate membership
Server: Add to group_history, save to file
Server → All Members: GROUP/receive
```

---

## Thread Safety Considerations

Currently, the data structures are **not thread-safe**. For production use, consider:

- Using `threading.Lock()` for dict modifications
- Using `queue.Queue` for message passing
- Implementing database storage instead of in-memory dicts

---

## Future Improvements

1. **Persistence**: Store data in SQLite or PostgreSQL
2. **Message IDs**: Add unique identifiers to messages
3. **Read Receipts**: Track message delivery/read status
4. **Media Support**: Handle file transfers
5. **Encryption**: End-to-end encryption for messages
6. **Search**: Full-text search in chat history
