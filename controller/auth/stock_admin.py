from fastapi import Depends,HTTPException
from database.db_config import get_connection
from stock_api import StockItem
from user_api import admin_required



def add_stock(stock: StockItem, current_user: dict = Depends(admin_required)):
    db = get_connection()
    cursor = db.cursor(dictionary=True)

    # Validate quantity
    if type(stock.quantity) is not int:
        raise HTTPException(status_code=400, detail="Quantity must be a number")

    if stock.quantity < 0:
        raise HTTPException(status_code=400, detail="Negative quantity is not allowed")

    # Check menu exists
    cursor.execute("SELECT id FROM menu WHERE id = %s", (stock.menu_id,))
    menu = cursor.fetchone()
    if not menu:
        cursor.close()
        db.close()
        raise HTTPException(status_code=404, detail="Menu not found")

    # Prevent duplicate stock
    cursor.execute("SELECT * FROM stock WHERE menu_id = %s", (stock.menu_id,))
    existing = cursor.fetchone()
    if existing:
        cursor.close()
        db.close()
        raise HTTPException(status_code=400, detail="Stock already exists for this menu")

    # Insert
    cursor.execute(
        "INSERT INTO stock (menu_id, quantity) VALUES (%s, %s)",
        (stock.menu_id, stock.quantity)
    )

    db.commit()
    cursor.close()
    db.close()

    return {"message": "Stock added successfully"}


def get_stock(current_user: dict = Depends(admin_required)):
    db = get_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT menu.id, menu.name, COALESCE(stock.quantity, 0) AS quantity
        FROM menu
        LEFT JOIN stock ON menu.id = stock.menu_id
    """)

    result = cursor.fetchall()

    cursor.close()
    db.close()

    return result


def update_stock(menu_id: int, data: StockItem, current_user: dict = Depends(admin_required)):
    db = get_connection()
    cursor = db.cursor(dictionary=True)

    # Validate quantity
    if not isinstance(data.quantity, int):
     raise HTTPException(status_code=400, detail="Quantity must be a valid integer")


    if data.quantity < 0:
        raise HTTPException(status_code=400, detail="Negative quantity is not allowed")

    # Check stock exists
    cursor.execute("SELECT * FROM stock WHERE menu_id = %s", (menu_id,))
    stock_exists = cursor.fetchone()

    if not stock_exists:
        cursor.close()
        db.close()
        raise HTTPException(status_code=404, detail="No stock found for this menu")

    # Update stock
    cursor.execute(
        "UPDATE stock SET quantity = %s WHERE menu_id = %s",
        (data.quantity, menu_id)
    )

    db.commit()
    cursor.close()
    db.close()

    return {"message": "Stock updated successfully"}
