
from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from jose import jwt
from passlib.context import CryptContext
import os

SECRET_KEY = os.getenv("SECRET_KEY", "demo-secret-key")
ALGORITHM = "HS256"

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

app = FastAPI(title="IndAcc Demo Memory Backend", version="0.1")

_users = {}
_user_by_email = {}
_positions = {}
_orders = {}
_next_id = 1

class RegisterPayload(BaseModel):
    email: str
    password: str
    full_name: Optional[str] = None

class PlaceOrder(BaseModel):
    symbol: str
    side: str
    qty: float
    price: float

def _hash(pw: str) -> str:
    return pwd_context.hash(pw)

def _verify(pw: str, h: str) -> bool:
    return pwd_context.verify(pw, h)

def _create_token(sub: int) -> str:
    payload = {"sub": str(sub)}
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def _get_user_from_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        uid = int(payload.get("sub"))
        return _users.get(uid)
    except Exception:
        return None

@app.post("/auth/register")
def register(p: RegisterPayload):
    global _next_id
    if p.email in _user_by_email:
        raise HTTPException(status_code=400, detail="email registered")
    uid = _next_id
    _next_id += 1
    _users[uid] = {"id": uid, "email": p.email, "hashed_password": _hash(p.password), "full_name": p.full_name}
    _user_by_email[p.email] = uid
    _positions[uid] = [{"symbol": "TCS", "qty": 10, "avg_price": 2500.0}, {"symbol": "INFY", "qty": 5, "avg_price": 1500.0}]
    _orders[uid] = []
    token = _create_token(uid)
    return {"access_token": token, "token_type": "bearer"}

@app.post("/auth/login")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    eid = form_data.username
    pw = form_data.password
    uid = _user_by_email.get(eid)
    if not uid:
        raise HTTPException(status_code=400, detail="incorrect credentials")
    user = _users[uid]
    if not _verify(pw, user["hashed_password"]):
        raise HTTPException(status_code=400, detail="incorrect credentials")
    token = _create_token(uid)
    return {"access_token": token, "token_type": "bearer"}

def _require_user(authorization: Optional[str] = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="missing or invalid auth")
    token = authorization.split(" ", 1)[1]
    user = _get_user_from_token(token)
    if not user:
        raise HTTPException(status_code=401, detail="invalid token")
    return user

@app.get("/portfolio")
def portfolio(authorization: Optional[str] = Header(None)):
    user = _require_user(authorization)
    uid = user["id"]
    return _positions.get(uid, [])

@app.post("/orders")
def place_order(order: PlaceOrder, authorization: Optional[str] = Header(None)):
    user = _require_user(authorization)
    uid = user["id"]
    o = {"symbol": order.symbol.upper(), "side": order.side.upper(), "qty": order.qty, "price": order.price, "status": "executed", "placed_at": datetime.utcnow().isoformat()}
    _orders.setdefault(uid, []).append(o)
    pos = _positions.setdefault(uid, [])
    found = next((p for p in pos if p["symbol"] == order.symbol.upper()), None)
    if order.side.upper() == "BUY":
        if found:
            new_qty = found["qty"] + order.qty
            new_avg = (found["qty"] * found["avg_price"] + order.qty * order.price) / new_qty
            found["qty"] = new_qty
            found["avg_price"] = new_avg
        else:
            pos.append({"symbol": order.symbol.upper(), "qty": order.qty, "avg_price": order.price})
    else:
        if found:
            found["qty"] = max(0, found["qty"] - order.qty)
            if found["qty"] == 0:
                pos.remove(found)
    return {"status": "executed"}

@app.get("/orders")
def list_orders(authorization: Optional[str] = Header(None)):
    user = _require_user(authorization)
    uid = user["id"]
    return _orders.get(uid, [])
