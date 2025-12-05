from database.db_config import get_connection


db=get_connection()

cursor=db.cursor()

table = """
CREATE TABLE IF NOT EXISTS menu(
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100),
    price float,
    created_by int,
    updated_by int,
    created_at timestamp default current_timestamp,
    updated_at timestamp default current_timestamp
);
"""
cursor.execute(table)
db.commit()

print("Table created successfully!")

cursor.close()
db.close()



