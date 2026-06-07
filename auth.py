import streamlit as st
import sqlite3
import hashlib
import os
import hmac

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'data', 'users.db')
def init_db():
    """Initializes the SQLite database and ensures the user table and default admin exist."""
    # Ensure the data directory exists
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        # Create users table if it doesn't exist
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        conn.commit()
        
        # Check if table is empty, and seed with default admin account
        cursor.execute("SELECT COUNT(*) FROM users")
        if cursor.fetchone()[0] == 0:
            # Seed default admin / admin
            admin_pwd_hash, admin_salt = hash_password("admin")
            cursor.execute(
                "INSERT INTO users (username, password_hash, salt) VALUES (?, ?, ?)",
                ("admin", admin_pwd_hash, admin_salt)
            )
            conn.commit()

def hash_password(password, salt=None):
    """Securely hashes a password using PBKDF2 HMAC SHA-256 with a unique salt."""
    if salt is None:
        salt = os.urandom(16).hex()
    pwd_hash = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        bytes.fromhex(salt),
        100000  # 100k iterations
    ).hex()
    return pwd_hash, salt

def register_user(username, password):
    """Registers a new user in the SQLite database."""
    username_clean = username.strip().lower()
    if not username_clean:
        return False, "⚠️ Username cannot be empty."
    if len(password) < 4:
        return False, "⚠️ Password must be at least 4 characters long."
        
    try:
        init_db()
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()
            
            # Check if user already exists
            cursor.execute("SELECT username FROM users WHERE username = ?", (username_clean,))
            if cursor.fetchone() is not None:
                return False, "❌ Username is already registered. Please choose another."
                
            # Create account
            pwd_hash, salt = hash_password(password)
            cursor.execute(
                "INSERT INTO users (username, password_hash, salt) VALUES (?, ?, ?)",
                (username_clean, pwd_hash, salt)
            )
            conn.commit()
            return True, "🎉 Registration successful! You can now Sign In."
    except Exception as e:
        return False, f"⚠️ Database error during registration: {e}"

def authenticate_user(username, password):
    """Verifies user credentials against the SQLite database."""
    username_clean = username.strip().lower()
    if not username_clean or not password:
        return False
        
    try:
        init_db()
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT password_hash, salt FROM users WHERE username = ?", (username_clean,))
            row = cursor.fetchone()
            
            if row is None:
                return False
                
            stored_hash, salt = row
            computed_hash, _ = hash_password(password, salt)
            
            # Prevent timing attacks using hmac.compare_digest
            return hmac.compare_digest(stored_hash, computed_hash)
    except Exception:
        return False

def init_auth_session():
    """Initializes the authenticated state and username keys in the Streamlit session state."""
    if "authenticated" not in st.session_state:
        st.session_state["authenticated"] = False
    if "username" not in st.session_state:
        st.session_state["username"] = None
    
    # Initialize the database on application load
    init_db()

def render_login_page():
    """Renders a premium, glassmorphic auth interface with Sign In and Registration capabilities."""
    # Inject CSS for premium glassmorphism styling
    st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&family=Plus+Jakarta+Sans:wght@300;400;600;700&display=swap');
        
        html, body, [class*="css"] {
            font-family: 'Plus Jakarta Sans', sans-serif;
        }
        
        .stApp {
            background-color: #0b0c10;
            color: #e0e0e0;
        }
        
        .login-card {
            background: rgba(30, 32, 41, 0.6);
            backdrop-filter: blur(12px);
            border: 1px solid rgba(255, 255, 255, 0.05);
            border-radius: 16px 16px 0 0;
            padding: 40px 40px 20px 40px;
            box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
            text-align: center;
            margin-top: 5vh;
        }
        
        .login-logo {
            font-size: 3rem;
            margin-bottom: 10px;
        }
        
        .login-header {
            background: linear-gradient(135deg, #6c5ce7 0%, #a8a5e6 50%, #00cec9 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-family: 'Outfit', sans-serif;
            font-size: 2.2rem;
            font-weight: 800;
            margin-bottom: 5px;
            text-shadow: 0 0 30px rgba(108, 92, 231, 0.2);
        }
        
        .login-subheader {
            color: #a0a0a0;
            font-size: 0.9rem;
            margin-bottom: 5px;
            line-height: 1.4;
        }
        
        /* Customize standard Streamlit tabs for premium glass tab design */
        div[data-testid="stTabBar"] {
            background: rgba(30, 32, 41, 0.6) !important;
            border-left: 1px solid rgba(255, 255, 255, 0.05) !important;
            border-right: 1px solid rgba(255, 255, 255, 0.05) !important;
            padding: 5px 40px 0 40px !important;
            margin: 0 !important;
            gap: 15px !important;
        }
        
        button[data-baseweb="tab"] {
            font-family: 'Outfit', sans-serif !important;
            font-weight: 600 !important;
            color: #a0a0a0 !important;
            background: transparent !important;
            border: none !important;
            font-size: 1.05rem !important;
            padding: 10px 16px !important;
            transition: all 0.3s ease !important;
        }
        
        button[data-baseweb="tab"][aria-selected="true"] {
            color: #00cec9 !important;
            border-bottom: 2px solid #00cec9 !important;
        }
        
        /* Glassmorphic box content for tabs */
        div[data-testid="stTabContent"] {
            background: rgba(30, 32, 41, 0.6) !important;
            backdrop-filter: blur(12px) !important;
            border: 1px solid rgba(255, 255, 255, 0.05) !important;
            border-top: none !important;
            border-radius: 0 0 16px 16px !important;
            padding: 25px 40px 40px 40px !important;
            box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3) !important;
            margin-bottom: 5vh !important;
        }
        
        /* Premium inputs */
        input {
            background-color: #111216 !important;
            color: #e0e0e0 !important;
            border: 1px solid #1f232d !important;
            border-radius: 8px !important;
            padding: 10px !important;
            transition: border-color 0.3s ease;
        }
        
        input:focus {
            border-color: #6c5ce7 !important;
            box-shadow: 0 0 0 1px #6c5ce7 !important;
        }
        
        /* Sleek Button */
        button[kind="secondaryFormSubmit"] {
            background: linear-gradient(135deg, #6c5ce7 0%, #4834d4 100%) !important;
            color: #ffffff !important;
            border: none !important;
            box-shadow: 0 4px 15px rgba(108, 92, 231, 0.4) !important;
            font-family: 'Outfit', sans-serif !important;
            font-weight: 600 !important;
            width: 100% !important;
            padding: 12px 0 !important;
            border-radius: 8px !important;
            cursor: pointer !important;
            transition: all 0.3s ease !important;
            margin-top: 15px !important;
        }
        
        button[kind="secondaryFormSubmit"]:hover {
            opacity: 0.95 !important;
            transform: translateY(-1px) !important;
            box-shadow: 0 6px 20px rgba(108, 92, 231, 0.5) !important;
        }
    </style>
    """, unsafe_allow_html=True)

    # Use centered grid columns to hold the login card
    _, col_center, _ = st.columns([1, 2, 1])

    with col_center:
        # Render the card header
        st.markdown("""
        <div class="login-card">
            <div class="login-logo">🏢</div>
            <div class="login-header">Indian Real Estate Price Prediction Portal</div>
            <div class="login-subheader">Valuation & Analytics Hub</div>
        </div>
        """, unsafe_allow_html=True)
        
        # Dual Tabs for Sign In and Register
        tabs = st.tabs(["🔒 Sign In", "📝 Create Account"])
        
        # --- TAB 1: SIGN IN ---
        with tabs[0]:
            with st.form("login_credentials"):
                username = st.text_input("Username", placeholder="e.g., admin", key="signin_user")
                password = st.text_input("Password", type="password", placeholder="••••••••", key="signin_pass")
                submit = st.form_submit_button("Sign In to Portal")
                
                if submit:
                    if not username.strip() or not password:
                        st.error("⚠️ Please complete both username and password fields.")
                    elif authenticate_user(username, password):
                        st.session_state["authenticated"] = True
                        st.session_state["username"] = username.strip()
                        st.success("🔒 Access Granted! Loading system...")
                        st.rerun()
                    else:
                        st.error("❌ Invalid username or password. Please try again.")
                        
        # --- TAB 2: REGISTER ---
        with tabs[1]:
            with st.form("register_credentials"):
                new_username = st.text_input("Choose Username", placeholder="e.g., raj_123", key="reg_user")
                new_password = st.text_input("Choose Password", type="password", placeholder="••••••••", key="reg_pass")
                confirm_password = st.text_input("Confirm Password", type="password", placeholder="••••••••", key="reg_confirm")
                submit_reg = st.form_submit_button("Register New Account")
                
                if submit_reg:
                    if not new_username.strip():
                        st.error("⚠️ Username is required.")
                    elif len(new_password) < 4:
                        st.error("⚠️ Password must be at least 4 characters long.")
                    elif new_password != confirm_password:
                        st.error("❌ Passwords do not match. Please verify.")
                    else:
                        success, message = register_user(new_username, new_password)
                        if success:
                            st.success(message)
                            st.info("💡 Switch to the 'Sign In' tab above to access the platform.")
                        else:
                            st.error(message)
