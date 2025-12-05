from fastapi import FastAPI,Depends,HTTPException
from database.db_config import get_connection   
def get_menu():
    db = get_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM menu")
    result = cursor.fetchall()

    cursor.close()
    db.close()

    return result