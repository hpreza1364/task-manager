# app.py
import streamlit as st
import json
import uuid
import hashlib
from datetime import datetime
import jdatetime

# ---------------------------
# Database & Config (همان کد قبلی)
# ---------------------------
USERS_FILE = "users.json"
TASKS_FILE = "tasks.json"

class Database:
    @staticmethod
    def load_users():
        try:
            if os.path.exists(USERS_FILE):
                with open(USERS_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except:
            pass
        return {}
    
    @staticmethod
    def save_users(users):
        try:
            with open(USERS_FILE, 'w', encoding='utf-8') as f:
                json.dump(users, f, ensure_ascii=False, indent=2)
            return True
        except:
            return False
    
    @staticmethod
    def load_tasks():
        try:
            if os.path.exists(TASKS_FILE):
                with open(TASKS_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except:
            pass
        return []
    
    @staticmethod
    def save_tasks(tasks):
        try:
            with open(TASKS_FILE, 'w', encoding='utf-8') as f:
                json.dump(tasks, f, ensure_ascii=False, indent=2)
            return True
        except:
            return False

class AuthSystem:
    @staticmethod
    def hash_password(password):
        return hashlib.sha256(password.encode()).hexdigest()
    
    @staticmethod
    def register(username, password, role="user"):
        users = Database.load_users()
        
        if username in users:
            return False, "Username already exists"
        
        users[username] = {
            'password': AuthSystem.hash_password(password),
            'role': role,
            'created_at': datetime.now().isoformat()
        }
        
        if Database.save_users(users):
            return True, "Registration successful"
        return False, "Registration failed"
    
    @staticmethod
    def login(username, password):
        users = Database.load_users()
        
        if username not in users:
            return False, "User not found", None
        
        if users[username]['password'] != AuthSystem.hash_password(password):
            return False, "Invalid password", None
        
        return True, "Login successful", users[username]['role']

# ---------------------------
# Streamlit App
# ---------------------------
def main():
    st.set_page_config(
        page_title="Task Manager Pro",
        page_icon="✅",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS for glass morphism
    st.markdown("""
    <style>
    .glass-container {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(10px);
        border-radius: 15px;
        border: 1px solid rgba(255, 255, 255, 0.2);
        padding: 20px;
        margin: 10px 0;
    }
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Initialize session state
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    if 'username' not in st.session_state:
        st.session_state.username = None
    if 'role' not in st.session_state:
        st.session_state.role = None
    
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>🚀 Task Manager Pro</h1>
        <p>Professional Task Management System</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Authentication
    if not st.session_state.logged_in:
        show_login_register()
    else:
        show_main_app()

def show_login_register():
    tab1, tab2 = st.tabs(["🔐 Login", "📝 Register"])
    
    with tab1:
        st.markdown('<div class="glass-container">', unsafe_allow_html=True)
        st.subheader("Login to Your Account")
        
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            login_btn = st.form_submit_button("Login")
            
            if login_btn:
                if username and password:
                    success, message, role = AuthSystem.login(username, password)
                    if success:
                        st.session_state.logged_in = True
                        st.session_state.username = username
                        st.session_state.role = role
                        st.success("Login successful!")
                        st.rerun()
                    else:
                        st.error(message)
                else:
                    st.warning("Please fill all fields")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with tab2:
        st.markdown('<div class="glass-container">', unsafe_allow_html=True)
        st.subheader("Create New Account")
        
        with st.form("register_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            confirm_password = st.text_input("Confirm Password", type="password")
            register_btn = st.form_submit_button("Register")
            
            if register_btn:
                if username and password:
                    if password == confirm_password:
                        success, message = AuthSystem.register(username, password)
                        if success:
                            st.success("Registration successful! Please login.")
                        else:
                            st.error(message)
                    else:
                        st.error("Passwords don't match")
                else:
                    st.warning("Please fill all fields")
        st.markdown('</div>', unsafe_allow_html=True)

def show_main_app():
    # Header
    col1, col2 = st.columns([3, 1])
    with col1:
        st.subheader(f"Welcome, {st.session_state.username}!")
    with col2:
        if st.button("🚪 Logout"):
            st.session_state.logged_in = False
            st.session_state.username = None
            st.session_state.role = None
            st.rerun()
    
    # Admin features
    if st.session_state.role == 'admin':
        show_admin_panel()
    
    # Main task management
    show_task_manager()

def show_admin_panel():
    st.markdown("---")
    st.subheader("👑 Admin Panel")
    
    tab1, tab2 = st.tabs(["👥 User Management", "📊 Statistics"])
    
    with tab1:
        users = Database.load_users()
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.write("### Current Users")
            for username, data in users.items():
                with st.container():
                    cols = st.columns([2, 1, 1, 1])
                    cols[0].write(f"**{username}**")
                    cols[1].write(data.get('role', 'user'))
                    cols[2].write(data.get('created_at', 'Unknown')[:10])
                    if username != 'admin':
                        if cols[3].button("Delete", key=f"del_{username}"):
                            del users[username]
                            Database.save_users(users)
                            st.rerun()
        
        with col2:
            st.write("### Add New User")
            with st.form("add_user_form"):
                new_username = st.text_input("Username")
                new_password = st.text_input("Password", type="password")
                new_role = st.selectbox("Role", ["user", "admin"])
                if st.form_submit_button("Add User"):
                    if new_username and new_password:
                        success, message = AuthSystem.register(new_username, new_password, new_role)
                        if success:
                            st.success("User added successfully!")
                            st.rerun()
                        else:
                            st.error(message)
    
    with tab2:
        tasks = Database.load_tasks()
        users = Database.load_users()
        
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Tasks", len(tasks))
        col2.metric("Total Users", len(users))
        col3.metric("Admin Users", len([u for u in users.values() if u.get('role') == 'admin']))

def show_task_manager():
    st.markdown("---")
    st.subheader("✅ Task Management")
    
    # Add task form
    with st.expander("➕ Add New Task", expanded=False):
        with st.form("add_task_form"):
            col1, col2 = st.columns(2)
            title = col1.text_input("Task Title")
            priority = col2.selectbox("Priority", ["Low", "Medium", "High", "Critical"])
            
            col3, col4 = st.columns(2)
            due_date = col3.text_input("Due Date (YYYY/MM/DD)", 
                                     value=jdatetime.date.today().strftime("%Y/%m/%d"))
            
            users = Database.load_users()
            assigned_options = ["All Users"] + list(users.keys())
            assigned_to = col4.selectbox("Assign To", assigned_options)
            
            description = st.text_area("Description")
            
            if st.form_submit_button("Create Task"):
                if title and due_date:
                    tasks = Database.load_tasks()
                    new_task = {
                        'id': str(uuid.uuid4()),
                        'title': title,
                        'description': description,
                        'priority': priority,
                        'due_date': due_date,
                        'assigned_to': assigned_to,
                        'created_by': st.session_state.username,
                        'created_at': datetime.now().isoformat(),
                        'status': 'Pending'
                    }
                    tasks.append(new_task)
                    Database.save_tasks(tasks)
                    st.success("Task created successfully!")
                    st.rerun()
                else:
                    st.warning("Please fill title and due date")
    
    # Tasks list
    tasks = Database.load_tasks()
    
    # Filters
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        filter_status = st.selectbox("Filter by Status", 
                                   ["All", "Pending", "In Progress", "Completed"])
    with col2:
        filter_priority = st.selectbox("Filter by Priority", 
                                     ["All", "Low", "Medium", "High", "Critical"])
    with col3:
        filter_assigned = st.selectbox("Filter by Assignment", 
                                     ["All", "My Tasks", "Assigned to Me"])
    
    # Apply filters
    filtered_tasks = tasks
    
    if filter_status != "All":
        filtered_tasks = [t for t in filtered_tasks if t['status'] == filter_status]
    
    if filter_priority != "All":
        filtered_tasks = [t for t in filtered_tasks if t['priority'] == filter_priority]
    
    if filter_assigned == "My Tasks":
        filtered_tasks = [t for t in filtered_tasks if t['created_by'] == st.session_state.username]
    elif filter_assigned == "Assigned to Me":
        filtered_tasks = [t for t in filtered_tasks if t['assigned_to'] in [st.session_state.username, "All Users"]]
    
    # Display tasks
    st.write(f"### Tasks ({len(filtered_tasks)})")
    
    for task in filtered_tasks:
        with st.container():
            st.markdown('<div class="glass-container">', unsafe_allow_html=True)
            
            col1, col2, col3 = st.columns([3, 1, 1])
            
            with col1:
                st.write(f"**{task['title']}**")
                if task['description']:
                    st.write(task['description'])
                st.write(f"*Assigned to: {task['assigned_to']}*")
            
            with col2:
                priority_color = {
                    "Low": "🟢",
                    "Medium": "🟡", 
                    "High": "🟠",
                    "Critical": "🔴"
                }
                st.write(f"{priority_color[task['priority']]} {task['priority']}")
                st.write(f"📅 {task['due_date']}")
            
            with col3:
                # Status update
                current_status = task['status']
                new_status = st.selectbox(
                    "Status",
                    ["Pending", "In Progress", "Completed"],
                    index=["Pending", "In Progress", "Completed"].index(current_status),
                    key=f"status_{task['id']}"
                )
                
                if new_status != current_status:
                    task['status'] = new_status
                    Database.save_tasks(tasks)
                    st.rerun()
                
                # Delete button (only for admins or task creator)
                if st.session_state.role == 'admin' or task['created_by'] == st.session_state.username:
                    if st.button("🗑️ Delete", key=f"delete_{task['id']}"):
                        tasks = [t for t in tasks if t['id'] != task['id']]
                        Database.save_tasks(tasks)
                        st.rerun()
            
            st.markdown('</div>', unsafe_allow_html=True)

if __name__ == "__main__":
    # Ensure admin user exists
    users = Database.load_users()
    if 'admin' not in users:
        AuthSystem.register('admin', 'admin123', 'admin')
    
    main()