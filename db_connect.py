import oracledb

def get_connection():
    return oracledb.connect(
        user="SRILAA",
        password="Srila1110",
        dsn="localhost:1521/XEPDB1"
    )