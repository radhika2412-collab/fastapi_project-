import mysql.connector
def get_connection():
    return mysql.connector.connect(
        host="wfsdb.mysql.database.azure.com",
        user="wfsadmin",
        password="worldofstones@123",
        database="college_rad"
    )