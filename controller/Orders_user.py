
from fastapi import HTTPException
from database.db_config import get_connection
from models.Orders import OrderModel

def place_order_controller(order: OrderModel, current_user: dict):
    db = get_connection()
    cursor = db.cursor(dictionary=True)

    # ✔ Validate menu_id and quantity (no string, no negative, no zero)
    if not isinstance(order.menu_id, int) or order.menu_id <= 0:
        raise HTTPException(status_code=400, detail="menu_id must be a positive integer")

    if not isinstance(order.quantity, int) or order.quantity <= 0:
        raise HTTPException(status_code=400, detail="quantity must be a positive integer")

    # 1. Check if menu item exists
    cursor.execute("SELECT * FROM menu WHERE id=%s", (order.menu_id,))
    menu_item = cursor.fetchone()

    if not menu_item:
        cursor.close()
        db.close()
        raise HTTPException(status_code=404, detail="Menu ID does not exist")

    menu_price = menu_item["price"]

    # 2. Check stock
    cursor.execute("SELECT * FROM stock WHERE menu_id=%s", (order.menu_id,))
    stock_item = cursor.fetchone()

    if not stock_item:
        cursor.close()
        db.close()
        raise HTTPException(status_code=400, detail="No stock found for this menu item")

    # 3. Check stock quantity
    if stock_item["quantity"] < order.quantity:
        cursor.close()
        db.close()
        raise HTTPException(status_code=400, detail="Insufficient stock available")

    # 4. Reduce stock
    new_quantity = stock_item["quantity"] - order.quantity
    cursor.execute(
        "UPDATE stock SET quantity=%s WHERE menu_id=%s",
        (new_quantity, order.menu_id)
    )

    # 5. Total bill
    total_bill = menu_price * order.quantity

    # 6. Insert order record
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
