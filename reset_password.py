"""Forgot your password? Run:  python reset_password.py you@example.com NewPassword123
(Works on the database configured by DATABASE_URL. Needs access to the server, so strangers can't use it.)"""
import sys
from auth import hash_password
from models import SessionLocal, User

if len(sys.argv) != 3 or len(sys.argv[2]) < 8:
    sys.exit("Usage: python reset_password.py EMAIL NEW_PASSWORD   (password: 8+ characters)")
with SessionLocal() as db:
    u = db.query(User).filter_by(email=sys.argv[1].strip().lower()).first()
    if not u:
        sys.exit("No account with that email")
    u.password_hash = hash_password(sys.argv[2]); db.commit(); print("Password updated")
