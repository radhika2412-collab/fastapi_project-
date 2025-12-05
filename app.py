from fastapi import FastAPI,Depends,HTTPException
from pydantic import BaseModel
from controller.auth.admin import admin_required
from controller.auth.login import login
from controller.auth.signup import signup
from controller.auth.user import get_current_user
from controller.menu_admin import  add_menu_function, delete_menu_function, update_menu_function
from controller.Orders_user import place_order_controller
from database.db_config import get_connection
from menu_api import menuitems
from models.login import LoginModel
from models.signup import SignupModel
from stock_api import StockItem
from controller.Orders_user import place_order_controller
from controller.auth.user import get_current_user
from models.Orders import OrderModel   

 

app = FastAPI()

# Include auth router

@app.post("/login")
def login_endpoint(user:LoginModel):
    return login(user) 
@app.post("/signup")
def signup_endpoint(user:SignupModel):
    return signup(user)

#user api
@app.get("/profile")
def profile(current_user = Depends(get_current_user)):
    return {"message": "You are logged in", "user": current_user}

#admin api
@app.get("/admin")
def admin(current_user = Depends(get_current_user)):
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin only access")
    return {"message": "Welcome Admin!"}


#get api

@app.get("/users")
def get_users():
    db = get_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT id, name, email, role, created_at, updated_at FROM user")
    users = cursor.fetchall()

    cursor.close()
    db.close()

    return {"users": users}


 
 #stock api

@app.post("/stock")
def create_stock(stock: StockItem, current_user: dict = Depends(admin_required)):
    db = get_connection()
    cursor = db.cursor(dictionary=True)

    # 1. Validate menu_id exists
    cursor.execute("SELECT id FROM menu WHERE id=%s", (stock.menu_id,))
    menu_item = cursor.fetchone()

    if not menu_item:
        cursor.close()
        db.close()
        raise HTTPException(status_code=400, detail="Invalid menu_id: Menu item does not exist")

    # 2. Validate quantity
    if not isinstance(stock.quantity, int):
        raise HTTPException(status_code=400, detail="Quantity must be a number")
    
    if stock.quantity < 0:
        raise HTTPException(status_code=400, detail="Negative quantity is not allowed")

    # 3. Insert stock
    cursor.execute("INSERT INTO stock (menu_id, quantity) VALUES (%s, %s)",
                   (stock.menu_id, stock.quantity))

    db.commit()
    cursor.close()
    db.close()

    return {"message": "Stock added successfully"}


@app.get("/stock")
def get_stock(current_user: dict = Depends(admin_required)):
    db = get_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT menu.id, menu.name, IFNULL(stock.quantity, 0) AS quantity
        FROM menu
        LEFT JOIN stock ON menu.id = stock.menu_id
    """)

    result = cursor.fetchall()

    cursor.close()
    db.close()

    return result

@app.put("/stock/{menu_id}")
def modify_stock(menu_id: int, data: StockItem, current_user: dict = Depends(admin_required)):
    db = get_connection()
    cursor = db.cursor(dictionary=True)

    # 1. Validate quantity
    if not isinstance(data.quantity, int):
        raise HTTPException(status_code=400, detail="Quantity must be a number")

    if data.quantity < 0:
        raise HTTPException(status_code=400, detail="Negative quantity is not allowed")

    # 2. Check menu_id exists
    cursor.execute("SELECT id FROM menu WHERE id=%s", (menu_id,))
    exists = cursor.fetchone()

    if not exists:
        cursor.close()
        db.close()
        raise HTTPException(status_code=400, detail="Menu ID does not exist")

    # 3. Check stock exists
    cursor.execute("SELECT * FROM stock WHERE menu_id = %s", (menu_id,))
    stock_entry = cursor.fetchone()

    if not stock_entry:
        cursor.close()
        db.close()
        raise HTTPException(status_code=404, detail="No stock found for this menu_id")

    # 4. Update stock
    cursor.execute(
        "UPDATE stock SET quantity=%s WHERE menu_id=%s",
        (data.quantity, menu_id)
    )

    db.commit()
    cursor.close()
    db.close()

    return {"message": "Stock updated successfully"}

 


 


#include order router
@app.post("/order")
def place_order_route(order: OrderModel, current_user: dict = Depends(get_current_user)):
    return place_order_controller(order, current_user)


#include menu_user router

@app.get("/menu")
def get_menu_route():
    db = get_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM menu")
    result = cursor.fetchall()

    cursor.close()
    db.close()

    return result

 


#include menu_admin router

 
@app.post("/menu")
def add_menu_route(
    items: menuitems,
    current_user: dict = Depends(admin_required)
):
    return add_menu_function(items, current_user)

@app.get("/menu")
def get_menu_route():
    db = get_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM menu")
    result = cursor.fetchall()

    cursor.close()
    db.close()

    return result


@app.put("/menu/{item_id}")
def update_menu_route(
    item_id: int,
    item: menuitems,
    current_user: dict = Depends(admin_required)
):
    return update_menu_function(item_id, item, current_user)

@app.delete("/menu/{item_id}")
def delete_menu_route(
    item_id: int,
    current_user: dict = Depends(admin_required)
):
    return delete_menu_function(item_id,current_user)




if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)