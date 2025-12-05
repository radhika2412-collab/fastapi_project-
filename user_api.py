from fastapi import FastAPI, HTTPException,Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from database.createTable.login import hash_password, verify_password
from database.db_config import get_connection

from jwt_handler import create_token, verify_token
from models.signup import SignupModel


app = FastAPI()
auth_scheme = HTTPBearer()
@app.post("/token")
def token_endpoint():
    return {"message": "Use /login to get token"}



@app.post("/signup")
def signup(user: SignupModel):
    db = get_connection()
    cursor = db.cursor()

    # Hash password correctly
    hashed_password = hash_password(user.password)

    cursor.execute(
        "INSERT INTO user (name, email, password, role) VALUES (%s, %s, %s, %s)",
        (user.name, user.email, hashed_password, user.role)
    )

    db.commit()
    cursor.close()
    db.close()

    return {"message": "User registered successfully"}
 
 
def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(auth_scheme)):
    token = credentials.credentials 
    data = verify_token(token)
    if not data:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return data

 

def admin_required(current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=403,
            detail="Access denied! Admins only."
        )
    return current_user


 # NORMAL PROTECTED API
@app.get("/profile")
def profile(current_user = Depends(get_current_user)):
    return {"message": "You are logged in", "user": current_user}

# ADMIN ONLY API
@app.get("/admin")
def admin(current_user = Depends(get_current_user)):
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin only access")
    return {"message": "Welcome Admin!"}


@app.get("/users")
def get_users():
    db = get_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT id, name, email, role, created_at, updated_at FROM user")
    users = cursor.fetchall()

    cursor.close()
    db.close()

    return {"users": users}
