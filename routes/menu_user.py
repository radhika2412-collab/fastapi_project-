#get api
from fastapi import FastAPI
from database.db_config import get_connection

app = FastAPI()
@app.get("/menu")
def get_menu():
    db = get_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM menu")
    result = cursor.fetchall()

    cursor.close()
    db.close()

    return result

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)