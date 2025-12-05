from fastapi import FastAPI,HTTPException,Depends
from database.db_config import get_connection
from pydantic import BaseModel
from menu_api import menuitems
from user_api import get_current_user,admin_required

 

def add_menu_function(items: menuitems, current_user: dict):
    if items.price < 0:
        raise HTTPException(status_code=400, detail="price cannot be negative")

    user_id = current_user["id"]
    db = get_connection()
    cursor = db.cursor()

    cursor.execute("SELECT * FROM menu WHERE name=%s", (items.name,))
    existing_item = cursor.fetchone()

    if existing_item:
        cursor.close()
        db.close()
        raise HTTPException(status_code=400, detail="Menu item already exists")

    query = """
        INSERT INTO menu (name, price, created_by, updated_by)
        VALUES (%s, %s, %s, %s)
    """
    values = (items.name, items.price, user_id, user_id)

    cursor.execute(query, values)
    db.commit()

    cursor.close()
    db.close()

    return {"message": "Menu item added successfully"}



 
def update_menu_function(item_id: int, item: menuitems, current_user: dict):
    user_id = current_user["id"]

    db = get_connection()
    cursor = db.cursor(dictionary=True)

    # Fetch the existing menu item
    cursor.execute("SELECT * FROM menu WHERE id=%s", (item_id,))
    existing = cursor.fetchone()

    if not existing:
        cursor.close()
        db.close()
        raise HTTPException(status_code=404, detail="Menu item ID not found")

    # ---- SIMPLE PRICE VALIDATION ----
    if item.price is not None:
        try:
            float(item.price)   # check if number
        except:
            raise HTTPException(status_code=400, detail="Price must be a valid number")

        if float(item.price) < 0:
            raise HTTPException(status_code=400, detail="Price cannot be negative")
     

    # Keep old values if not provided
    updated_name = item.name if item.name is not None else existing["name"]
    updated_price = item.price if item.price is not None else existing["price"]

    
    cursor.execute("""
        UPDATE menu 
        SET name=%s, price=%s, updated_by=%s
        WHERE id=%s
    """, (updated_name, updated_price, user_id, item_id))

    db.commit()
    cursor.close()
    db.close()

    return {"message": "Menu item updated successfully"}


 

def delete_menu_function(item_id: int, current_user: dict):
    db = get_connection()
    cursor = db.cursor()

    # optional: check existence first
    cursor.execute("SELECT id FROM menu WHERE id=%s", (item_id,))
    if not cursor.fetchone():
        cursor.close()
        db.close()
        raise HTTPException(status_code=404, detail="Menu item ID not found")

    cursor.execute("DELETE FROM menu WHERE id=%s", (item_id,))
    db.commit()

    cursor.close()
    db.close()

    return {"message": "Menu item deleted successfully!"}


