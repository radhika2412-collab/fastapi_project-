from fastapi import FastAPI,HTTPException,Depends
from database.db_config import get_connection
from pydantic import BaseModel
from user_api import get_current_user,admin_required
class menuitems(BaseModel):
     name:str=None
     price:float=None
      
app=FastAPI()
#post api
@app.post("/menu")
def add_menu(
    items: menuitems,
    current_user: dict = Depends(admin_required)
):
    if items.price<0:
        raise HTTPException(status_code=400,detail="price cannot be negative")
    user_id = current_user["id"]

    db = get_connection()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM menu WHERE name=%s", (items.name,))
    existing_item = cursor.fetchone()

    if existing_item:
        cursor.close()
        db.close()
        raise HTTPException(status_code=400, detail="Menu item already exists")
    user_id = current_user["id"]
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



#get api
@app.get("/menu")
def get_menu():
    db = get_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM menu")
    result = cursor.fetchall()

    cursor.close()
    db.close()

    return result

 

 
#update api
@app.put("/menu/{item_id}")
def update_menu_item(
    item_id: int,
    item: menuitems,
    current_user: dict = Depends(admin_required)
):
    user_id = current_user["id"]   # logged in user ID

    db = get_connection()
    cursor = db.cursor()

    cursor.execute("SELECT id FROM menu WHERE id=%s", (item_id,))
    menu_item = cursor.fetchone()

    if not menu_item:
        cursor.close()
        db.close()
        raise HTTPException(status_code=404, detail="Menu item ID not found")

    cursor.execute("""
        UPDATE menu 
        SET name=%s, price=%s, updated_by=%s
        WHERE id=%s
    """, (item.name, item.price, user_id, item_id))



    db.commit()
    cursor.close()
    db.close()

    return {"message": "Menu item updated successfully"}



@app.delete("/menu/{item_id}")
def delete_menu_item(
    item_id: int,
    current_user: dict = Depends(admin_required)
      
):
    db = get_connection()
    cursor = db.cursor()

    cursor.execute("DELETE FROM menu WHERE id=%s", (item_id,))
    db.commit()

    cursor.close()
    db.close()

    return {"message": "Menu item deleted successfully!"}








