from fastapi import FastAPI,Depends,HTTPException
from database.db_config import get_connection
from user_api import get_current_user,admin_required
from pydantic import BaseModel

app=FastAPI()
db=get_connection()
cursor=db.cursor()


class StockItem(BaseModel):
    menu_id: int
    quantity: int
#post api
@app.post("/stock")
def add_stock(stock: StockItem, current_user: dict = Depends(admin_required)):
    db = get_connection()
    cursor = db.cursor()
    if stock.quantity < 0:
     raise HTTPException(status_code=400, detail="Negative quantity is not allowed")

    cursor.execute("""
        INSERT INTO stock (menu_id, quantity)
        VALUES (%s, %s)
    """, (stock.menu_id, stock.quantity))

    db.commit()
    cursor.close()
    db.close()

    return {"message": "Stock added successfully"}

#get api
@app.get("/stock")
def get_stock(current_user: dict = Depends(admin_required)):
    db = get_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT menu.id, menu.name, stock.quantity
        FROM menu
        LEFT JOIN stock ON menu.id = stock.menu_id
    """)

    result = cursor.fetchall()

    cursor.close()
    db.close()

    return result

#update api
@app.put("/stock/{menu_id}")
def update_stock(menu_id: int, data: StockItem, current_user: dict = Depends(admin_required)):
    if data.quantity < 0:
     raise HTTPException(status_code=400, detail="Negative quantity is not allowed")
    db = get_connection()
    cursor = db.cursor()

    cursor.execute(
        "UPDATE stock SET quantity=%s WHERE menu_id=%s",
        (data.quantity, menu_id)
    )

    db.commit()
    cursor.close()
    db.close()

    return {"message": "Stock updated successfully"}
