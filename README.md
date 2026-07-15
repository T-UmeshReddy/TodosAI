# Smart Todo Manager

## Project Overview
Smart Todo Manager is a modern, production-ready full-stack web application designed for comprehensive task management. It features a beautiful UI inspired by modern platforms like Notion and GitHub, utilizing glassmorphism and subtle animations. The application is built using Python Flask for the backend, Bootstrap 5 and vanilla JavaScript for the frontend, and utilizes JSON files for database storage, eliminating the need for traditional databases.

## Features
- **User Authentication:** Secure registration, login, and session management with password hashing.
- **Dashboard Analytics:** Beautiful visualizations using Chart.js to track completed, pending, and category-wise tasks.
- **Advanced Todo Management:** Create, read, update, delete, search, sort, and filter todos.
- **Themes:** Dark Mode and Light Mode toggles for a personalized experience.
- **Modern UI/UX:** Responsive design, glassmorphism, toast notifications, loading spinners, and CSS animations.
- **No External Database Required:** All data is neatly stored in local JSON files.

## Installation

### Prerequisites
- Python 3.8+ installed on your machine.

### Virtual Environment
We recommend creating a virtual environment to manage dependencies:
```bash
python -m venv venv

# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

### Install Requirements
```bash
pip install -r requirements.txt
```

### Run Application
```bash
python app.py
```
Then navigate to `http://127.0.0.1:5000` in your browser.

## Folder Structure
```
todo-app/
│
├── app.py
├── requirements.txt
├── render.yaml
├── Procfile
├── README.md
│
├── database/
│      users.json
│      todos.json
│
├── static/
│      css/
│          style.css
│      js/
│          script.js
│      images/
│
├── templates/
│      base.html
│      index.html
│      login.html
│      register.html
│      dashboard.html
│      todos.html
│      add_todo.html
│      edit_todo.html
│      profile.html
│      settings.html
│      404.html
│
└── utils/
       auth.py
       database.py
       validators.py
```

## Deployment on Render
This app is configured to be deployed on Render out of the box.
1. Create a new Web Service on Render and connect your GitHub repository containing this app.
2. Render will automatically detect the `render.yaml` and configure the build and start commands.
3. Your app will be live with secure routing and data persistence (Note: Free tier Render instances spin down, which might reset JSON files if not using a persistent disk. For production persistence, consider adding a Render Disk to the `/database` folder or upgrading to a database).

## Screenshots Placeholder
*(Add screenshots of your application here)*
