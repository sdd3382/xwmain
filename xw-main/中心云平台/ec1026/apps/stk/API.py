import pymysql
from db_utils import db_config

def getcontent(name, ID):
    LAT, LON, ALT = None, None, None
    db = pymysql.connect(**db_config)
    cursor = db.cursor()
    sql = 'select * from ' + name + ';'
    cursor.execute(sql)
    usercontent = cursor.fetchall()
    row = usercontent[ID]
    LAT, LON, ALT = row[1], row[2], row[3]
    db.close()
    return LAT, LON, ALT


if __name__ == '__main__':
    ID = 99
    name = "master"
    LAT, LON, ALT = getcontent(name, ID)
    print(LAT, LON, ALT)