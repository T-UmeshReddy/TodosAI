import re
from email_validator import validate_email, EmailNotValidError
from utils.database import get_user_by_username, get_user_by_email

def validate_registration(first_name, last_name, username, email, password, confirm_password):
    errors = []

    if not all([first_name, last_name, username, email, password, confirm_password]):
        errors.append("All fields are required.")
    
    if password != confirm_password:
        errors.append("Passwords do not match.")
    
    if len(password) < 6:
        errors.append("Password must be at least 6 characters long.")
    
    if not re.match(r"^[a-zA-Z0-9_]+$", username):
        errors.append("Username can only contain alphanumeric characters and underscores.")
    
    if get_user_by_username(username):
        errors.append("Username is already taken.")
        
    try:
        valid = validate_email(email, check_deliverability=False)
        email = valid.normalized
        if get_user_by_email(email):
            errors.append("Email is already registered.")
    except EmailNotValidError as e:
        errors.append(str(e))
        
    return errors, email

def validate_todo(title, category, priority):
    errors = []
    if not title:
        errors.append("Title is required.")
    
    valid_categories = ["Personal", "Work", "Study", "Shopping", "Fitness", "Others"]
    if category not in valid_categories:
        errors.append("Invalid category selected.")
        
    valid_priorities = ["High", "Medium", "Low"]
    if priority not in valid_priorities:
        errors.append("Invalid priority selected.")
        
    return errors
