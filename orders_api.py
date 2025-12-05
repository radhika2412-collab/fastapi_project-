from fastapi import FastAPI,Depends,HTTPException
from database.db_config import get_connection
from user_api import get_current_user
from pydantic import BaseModel

class ordermodel(BaseModel):
    menu_id: int
    quantity: int


app=FastAPI()
@app.post("/order")
def place_order(order: ordermodel, current_user: dict = Depends(get_current_user)):
    db = get_connection()
    cursor = db.cursor(dictionary=True)

    # 1. Check if menu item exists
    cursor.execute("SELECT * FROM menu WHERE id=%s", (order.menu_id,))
    menu_item = cursor.fetchone()

    if not menu_item:
        raise HTTPException(status_code=404, detail="Menu item not found")

    # Get menu price
    menu_price = menu_item["price"]

    # 2. Check stock
    cursor.execute("SELECT * FROM stock WHERE menu_id=%s", (order.menu_id,))
    stock_item = cursor.fetchone()

    if not stock_item:
        raise HTTPException(status_code=400, detail="Stock not available for this item")

    # 3. Check stock quantity
    if stock_item["quantity"] < order.quantity:
        raise HTTPException(status_code=400, detail="Not enough stock available")

    # 4. Reduce stock
    new_quantity = stock_item["quantity"] - order.quantity

    cursor.execute(
        "UPDATE stock SET quantity=%s WHERE menu_id=%s",
        (new_quantity, order.menu_id)
    )

    # 5. Total bill
    total_bill = menu_price * order.quantity

    # 6. Insert order + total_bill
    cursor.execute(
        """
        INSERT INTO orders (user_id, menu_id, order_qty, total_bill)
        VALUES (%s, %s, %s, %s)
        """,
        (current_user["id"], order.menu_id, order.quantity, total_bill)
    )

    db.commit()
    cursor.close()
    db.close()

    return {
        "message": "Order placed successfully",
        "item": menu_item["name"],
        "quantity_ordered": order.quantity,
        "price_per_item": menu_price,
        "total_bill": total_bill,
        "remaining_stock": new_quantity
    }

