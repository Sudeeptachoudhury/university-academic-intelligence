"""Signup / login (scrypt password hashing + JWT) and per-request ownership checks."""
import hashlib, hmac, os, secrets, time
from collections import defaultdict
from contextvars import ContextVar
from pathlib import Path
from typing import Optional

import jwt
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field

from models import SessionLocal, Student, User

ALGO, TTL = "HS256", 7 * 24 * 3600


def _secret():
    if os.getenv("SECRET_KEY"):
        return os.environ["SECRET_KEY"]
    f = Path(__file__).parent / ".secret_key"  # dev fallback: generated once, keep it out of git
    if not f.exists():
        f.write_text(secrets.token_hex(32))
    return f.read_text().strip()


SECRET = _secret()
CURRENT_USER: ContextVar[Optional[int]] = ContextVar("current_user", default=None)
PUBLIC = {"/api/auth/signup", "/api/auth/login", "/api/auth/status", "/api/catalog"}
router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def hash_password(pw: str) -> str:
    salt = os.urandom(16)
    return f"scrypt${salt.hex()}${hashlib.scrypt(pw.encode(), salt=salt, n=2 ** 14, r=8, p=1, dklen=32).hex()}"


def verify_password(pw: str, stored: str) -> bool:
    try:
        _, salt, digest = stored.split("$")
        new = hashlib.scrypt(pw.encode(), salt=bytes.fromhex(salt), n=2 ** 14, r=8, p=1, dklen=32)
        return hmac.compare_digest(new.hex(), digest)
    except Exception:
        return False


def make_token(uid: int) -> str:
    return jwt.encode({"sub": str(uid), "exp": int(time.time()) + TTL}, SECRET, algorithm=ALGO)


async def auth_dep(request: Request):
    """App-wide dependency: every /api route except signup/login/catalog needs a valid token."""
    path = request.url.path
    if not path.startswith("/api") or path in PUBLIC:
        return
    h = request.headers.get("authorization", "")
    if not h.lower().startswith("bearer "):
        raise HTTPException(401, "Please log in")
    try:
        CURRENT_USER.set(int(jwt.decode(h[7:], SECRET, algorithms=[ALGO])["sub"]))
    except Exception:
        raise HTTPException(401, "Session expired. Please log in again")


def owned_student(db, sid):
    s = db.get(Student, sid); uid = CURRENT_USER.get()
    if not s or uid is None or s.user_id != uid:
        raise HTTPException(404, "Student not found")  # 404, not 403: don't reveal that other profiles exist
    return s


def admin_user(db=Depends(get_db)):
    u = db.get(User, CURRENT_USER.get())
    if not u or not u.is_admin:
        raise HTTPException(403, "Admins only")
    return u


class Cred(BaseModel):
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", max_length=200)
    password: str = Field(min_length=8, max_length=128)


_fails = defaultdict(list)


@router.post("/api/auth/signup")
def signup(p: Cred, db=Depends(get_db)):
    email = p.email.strip().lower()
    if db.query(User).filter_by(email=email).first():
        raise HTTPException(409, "An account with this email already exists")
    first = db.query(User).count() == 0
    admins = {e.strip().lower() for e in os.getenv("ADMIN_EMAILS", "").split(",") if e.strip()}
    u = User(email=email, password_hash=hash_password(p.password), is_admin=(email in admins) or (first and not admins))
    db.add(u); db.commit()
    if first:  # the first account adopts profiles created before logins existed
        db.query(Student).filter(Student.user_id.is_(None)).update({"user_id": u.id}); db.commit()
    return {"token": make_token(u.id), "email": u.email, "is_admin": bool(u.is_admin)}


@router.post("/api/auth/login")
def login(p: Cred, db=Depends(get_db)):
    email = p.email.strip().lower(); now = time.time()
    _fails[email] = [t for t in _fails[email] if now - t < 600]
    if len(_fails[email]) >= 8:
        raise HTTPException(429, "Too many attempts. Try again in a few minutes")
    u = db.query(User).filter_by(email=email).first()
    if not u or not verify_password(p.password, u.password_hash):
        _fails[email].append(now)
        raise HTTPException(401, "Incorrect email or password. If you haven't created an account yet, choose 'Create an account'")
    return {"token": make_token(u.id), "email": u.email, "is_admin": bool(u.is_admin)}


@router.get("/api/auth/status")
def auth_status(db=Depends(get_db)):
    return {"has_users": db.query(User).count() > 0}


@router.get("/api/auth/me")
def me(db=Depends(get_db)):
    u = db.get(User, CURRENT_USER.get())
    if not u:
        raise HTTPException(401, "Please log in")
    return {"email": u.email, "is_admin": bool(u.is_admin)}
