from database.db_config import get_connection
 
db=get_connection()
cursor=db.cursor()

table="""  
create table if not exists stock(
id int auto_increment primary key,
menu_id int not null,
quantity  int not null default 0,
updated_at timestamp default current_timestamp on update current_timestamp,
foreign key (menu_id) references menu(id) on delete cascade
);

"""
cursor.execute(table)
db.commit()

cursor.close()
db.close()