

from database.db_config import get_connection


db=get_connection()
cursor=db.cursor()
table=""" 
create table if not exists orders(
id int auto_increment primary key,
user_id int,
menu_id int,
order_qty int,
created_at timestamp default current_timestamp
 
);

"""

cursor.execute(table)
cursor.execute("""
ALTER TABLE orders 
ADD COLUMN IF NOT EXISTS total_bill FLOAT;
""")
db.commit()
cursor.close()

db.close()
