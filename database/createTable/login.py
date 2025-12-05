import bcrypt

from database.db_config import get_connection


#for signup password:
def hash_password(password):
     return bcrypt.hashpw(password.encode(), bcrypt.gensalt())
#for login password:
def verify_password(plain_password: str, hashed_password: str):
    return bcrypt.checkpw(
        plain_password.encode("utf-8"),
        hashed_password.encode("utf-8")
    )


db = get_connection()
cursor = db.cursor()

# Create table query
table = """
CREATE TABLE IF NOT EXISTS user(
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100),
    email VARCHAR(100) UNIQUE,
    password VARCHAR(255),
    role ENUM('admin','user') DEFAULT 'user',
    created_at timestamp default current_timestamp,
    updated_at timestamp default current_timestamp
);
"""

cursor.execute(table)
db.commit()

print("Table created successfully!")

cursor.close()
db.close()