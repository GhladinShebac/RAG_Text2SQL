import pymysql

def connect_db(host, user, password, database):
    return pymysql.connect(
        host=host,
        user=user,
        password=password,
        database=database
    )