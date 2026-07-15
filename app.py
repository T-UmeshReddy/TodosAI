from flask import Flask, render_template, request, redirect, url_for, flash, session
import os
from datetime import datetime

from utils.auth import hash_password, verify_password, login_required
from utils.database import (
    create_user, get_user_by_username, get_user_by_email, get_user_by_id, update_user,
    create_todo, get_all_todos, get_todo_by_id, update_todo, delete_todo
)
from utils.validators import validate_registration, validate_todo

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'super-secret-development-key-123')

# --- Context Processors ---
@app.context_processor
def inject_now():
    now = datetime.now()
    hour = now.hour
    if hour < 12:
        greeting = "Good Morning"
    elif 12 <= hour < 17:
        greeting = "Good Afternoon"
    else:
        greeting = "Good Evening"
        
    return {
        'current_year': now.year,
        'today_date': now.strftime("%A, %b %d"),
        'current_time': now.strftime("%I:%M %p"),
        'greeting': greeting
    }

# --- Error Handlers ---
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

# --- Routes ---

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        first_name = request.form.get('first_name', '').strip()
        last_name = request.form.get('last_name', '').strip()
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        errors, valid_email = validate_registration(
            first_name, last_name, username, email, password, confirm_password
        )
        
        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('register.html')
            
        hashed_pw = hash_password(password)
        new_user = {
            "firstname": first_name,
            "lastname": last_name,
            "username": username,
            "email": valid_email,
            "password": hashed_pw
        }
        create_user(new_user)
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
        
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        username_input = request.form.get('username', '').strip()
        password_input = request.form.get('password', '')
        remember = request.form.get('remember')
        
        user = get_user_by_username(username_input) or get_user_by_email(username_input)
        
        if user and verify_password(password_input, user['password']):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['user_firstname'] = user['firstname']
            session['user_lastname'] = user['lastname']
            
            # Note: Production apps should implement proper remember me tokens
            if remember:
                session.permanent = True
                
            flash('Successfully logged in!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password.', 'danger')
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    user_id = session.get('user_id')
    all_todos = get_all_todos(user_id)
    
    total_tasks = len(all_todos)
    completed_tasks = sum(1 for t in all_todos if t.get('status') == 'Completed')
    pending_tasks = total_tasks - completed_tasks
    completion_percentage = int((completed_tasks / total_tasks * 100)) if total_tasks > 0 else 0
    
    # Chart Data Setup
    valid_categories = ["Personal", "Work", "Study", "Shopping", "Fitness", "Others"]
    category_counts_map = {cat: 0 for cat in valid_categories}
    for t in all_todos:
        cat = t.get('category')
        if cat in category_counts_map:
            category_counts_map[cat] += 1
            
    # Recent Tasks (last 5)
    sorted_todos = sorted(all_todos, key=lambda x: x.get('created_at', ''), reverse=True)
    recent_todos = sorted_todos[:5]
    
    return render_template(
        'dashboard.html',
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        pending_tasks=pending_tasks,
        completion_percentage=completion_percentage,
        recent_todos=recent_todos,
        chart_categories=valid_categories,
        chart_category_counts=[category_counts_map[c] for c in valid_categories]
    )

@app.route('/todos')
@login_required
def todos():
    user_id = session.get('user_id')
    user_todos = get_all_todos(user_id)
    
    # Filtering
    search = request.args.get('search', '').lower()
    status = request.args.get('status', '')
    category = request.args.get('category', '')
    sort_by = request.args.get('sort', 'newest')
    
    filtered_todos = []
    for t in user_todos:
        if search and search not in t.get('title', '').lower() and search not in t.get('description', '').lower():
            continue
        if status and t.get('status') != status:
            continue
        if category and t.get('category') != category:
            continue
        filtered_todos.append(t)
        
    # Sorting
    if sort_by == 'newest':
        filtered_todos.sort(key=lambda x: x.get('created_at', ''), reverse=True)
    elif sort_by == 'oldest':
        filtered_todos.sort(key=lambda x: x.get('created_at', ''))
    elif sort_by == 'due_date':
        filtered_todos.sort(key=lambda x: x.get('due_date', ''))
        
    return render_template('todos.html', todos=filtered_todos)

@app.route('/todos/add', methods=['GET', 'POST'])
@login_required
def add_todo():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        category = request.form.get('category', 'Others')
        priority = request.form.get('priority', 'Medium')
        due_date = request.form.get('due_date', '')
        due_time = request.form.get('due_time', '')
        
        errors = validate_todo(title, category, priority)
        if errors:
            for error in errors:
                flash(error, 'danger')
            return redirect(url_for('add_todo'))
            
        new_todo = {
            "user_id": session.get('user_id'),
            "title": title,
            "description": description,
            "category": category,
            "priority": priority,
            "status": "Pending",
            "due_date": due_date,
            "due_time": due_time
        }
        create_todo(new_todo)
        flash('Task created successfully!', 'success')
        return redirect(url_for('todos'))
        
    return render_template('add_todo.html')

@app.route('/todos/edit/<int:todo_id>', methods=['GET', 'POST'])
@login_required
def edit_todo(todo_id):
    user_id = session.get('user_id')
    todo = get_todo_by_id(todo_id, user_id)
    
    if not todo:
        flash('Task not found.', 'danger')
        return redirect(url_for('todos'))
        
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        category = request.form.get('category', 'Others')
        priority = request.form.get('priority', 'Medium')
        due_date = request.form.get('due_date', '')
        due_time = request.form.get('due_time', '')
        
        errors = validate_todo(title, category, priority)
        if errors:
            for error in errors:
                flash(error, 'danger')
            return redirect(url_for('edit_todo', todo_id=todo_id))
            
        updated_data = {
            "title": title,
            "description": description,
            "category": category,
            "priority": priority,
            "due_date": due_date,
            "due_time": due_time
        }
        if update_todo(todo_id, user_id, updated_data):
            flash('Task updated successfully!', 'success')
        else:
            flash('Failed to update task.', 'danger')
        return redirect(url_for('todos'))
        
    return render_template('edit_todo.html', todo=todo)

@app.route('/todos/update_status/<int:todo_id>', methods=['POST'])
@login_required
def update_todo_status(todo_id):
    user_id = session.get('user_id')
    status = request.form.get('status')
    
    if status in ['Pending', 'Completed']:
        if update_todo(todo_id, user_id, {"status": status}):
            flash(f'Task marked as {status}!', 'success')
        else:
            flash('Failed to update status.', 'danger')
    return redirect(url_for('todos'))

@app.route('/todos/delete/<int:todo_id>', methods=['POST'])
@login_required
def delete_todo_route(todo_id):
    user_id = session.get('user_id')
    if delete_todo(todo_id, user_id):
        flash('Task deleted successfully!', 'success')
    else:
        flash('Failed to delete task.', 'danger')
    return redirect(url_for('todos'))

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    user_id = session.get('user_id')
    user = get_user_by_id(user_id)
    
    if request.method == 'POST':
        firstname = request.form.get('firstname', '').strip()
        lastname = request.form.get('lastname', '').strip()
        current_password = request.form.get('current_password', '')
        new_password = request.form.get('new_password', '')
        confirm_new_password = request.form.get('confirm_new_password', '')
        
        updates = {}
        if firstname and firstname != user['firstname']:
            updates['firstname'] = firstname
            session['user_firstname'] = firstname
        if lastname and lastname != user['lastname']:
            updates['lastname'] = lastname
            session['user_lastname'] = lastname
            
        if current_password:
            if not verify_password(current_password, user['password']):
                flash('Incorrect current password.', 'danger')
                return redirect(url_for('profile'))
            if new_password != confirm_new_password:
                flash('New passwords do not match.', 'danger')
                return redirect(url_for('profile'))
            if len(new_password) < 6:
                flash('New password must be at least 6 characters.', 'danger')
                return redirect(url_for('profile'))
            updates['password'] = hash_password(new_password)
            
        if updates:
            update_user(user_id, updates)
            flash('Profile updated successfully!', 'success')
            return redirect(url_for('profile'))
            
    return render_template('profile.html', user=user)

@app.route('/settings')
@login_required
def settings():
    return render_template('settings.html')

if __name__ == '__main__':
    # Ensure database is initialized before starting
    from utils.database import _ensure_db_exists, USERS_DB, TODOS_DB
    _ensure_db_exists(USERS_DB)
    _ensure_db_exists(TODOS_DB)
    app.run(debug=True, port=5000)
