from database.createTable.login import hash_password
from database.db_config import get_connection
from models.signup import SignupModel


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


