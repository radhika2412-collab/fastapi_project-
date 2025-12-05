from fastapi import FastAPI,Depends,HTTPException
from controller.auth.stock_admin import add_stock
from controller.auth.user import get_current_user
from database.db_config import get_connection
from stock_api import StockItem
app = FastAPI()


@app.post("/stock")
def add_stock(stock: StockItem, current_user: dict = Depends(get_current_user)):
    return add_stock(stock, current_user)


@app.get("/stock")
def get_stock(current_user: dict = Depends(get_current_user)):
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


@app.put("/stock/{menu_id}")
def update_stock(menu_id: int, data: StockItem):
    return update_stock(menu_id, data)

 
