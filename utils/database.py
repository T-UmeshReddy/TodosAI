import json
import os
from datetime import datetime

# Database paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_DIR = os.path.join(BASE_DIR, 'database')
USERS_DB = os.path.join(DB_DIR, 'users.json')
TODOS_DB = os.path.join(DB_DIR, 'todos.json')

def _ensure_db_exists(filepath):
    if not os.path.exists(filepath):
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump([], f)

def read_json(filepath):
    _ensure_db_exists(filepath)
    with open(filepath, 'r', encoding='utf-8') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []

def write_json(filepath, data):
    _ensure_db_exists(filepath)
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4)

# --- User Operations ---

def get_all_users():
    return read_json(USERS_DB)

def get_user_by_username(username):
    users = get_all_users()
    for user in users:
        if user['username'] == username:
            return user
    return None

def get_user_by_email(email):
    users = get_all_users()
    for user in users:
        if user['email'] == email:
            return user
    return None

def get_user_by_id(user_id):
    users = get_all_users()
    for user in users:
        if user['id'] == user_id:
            return user
    return None

def create_user(user_data):
    users = get_all_users()
    # Generate ID
    new_id = 1 if not users else max(u['id'] for u in users) + 1
    user_data['id'] = new_id
    users.append(user_data)
    write_json(USERS_DB, users)
    return user_data

def update_user(user_id, updated_data):
    users = get_all_users()
    for i, user in enumerate(users):
        if user['id'] == user_id:
            users[i].update(updated_data)
            write_json(USERS_DB, users)
            return True
    return False

# --- Todo Operations ---

def get_all_todos(user_id=None):
    todos = read_json(TODOS_DB)
    if user_id is not None:
        return [t for t in todos if t['user_id'] == user_id]
    return todos

def get_todo_by_id(todo_id, user_id=None):
    todos = get_all_todos(user_id)
    for todo in todos:
        if todo['id'] == todo_id:
            return todo
    return None

def create_todo(todo_data):
    todos = read_json(TODOS_DB)
    new_id = 1 if not todos else max(t['id'] for t in todos) + 1
    todo_data['id'] = new_id
    todo_data['created_at'] = datetime.now().isoformat()
    todos.append(todo_data)
    write_json(TODOS_DB, todos)
    return todo_data

def update_todo(todo_id, user_id, updated_data):
    todos = read_json(TODOS_DB)
    for i, todo in enumerate(todos):
        if todo['id'] == todo_id and todo['user_id'] == user_id:
            todos[i].update(updated_data)
            write_json(TODOS_DB, todos)
            return True
    return False

def delete_todo(todo_id, user_id):
    todos = read_json(TODOS_DB)
    new_todos = [t for t in todos if not (t['id'] == todo_id and t['user_id'] == user_id)]
    if len(todos) != len(new_todos):
        write_json(TODOS_DB, new_todos)
        return True
    return False
