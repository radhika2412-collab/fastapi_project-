from fastapi import HTTPException
from database.createTable.login import verify_password
from database.db_config import get_connection
from jwt_handler import create_token


def login(user):
    db = get_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM user WHERE email=%s", (user.email,))
    result = cursor.fetchone()

    if not result:
        raise HTTPException(status_code=400, detail="Email not found")

    if not verify_password(user.password, result["password"]):
        raise HTTPException(status_code=400, detail="Incorrect password")
    token = create_token({
        "id": result["id"],
        "email": result["email"],
        "role": result["role"]
    })

    return {"token": token}
