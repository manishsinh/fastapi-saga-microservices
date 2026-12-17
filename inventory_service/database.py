
from sqlalchemy import create_engine,text

DATABASE_URL = 'sqlite:///./inventory.db'

engine  =  create_engine(DATABASE_URL,
                        connect_args={"check_same_thread" : False} )

with engine.begin() as connection:
    connection.execute(text("""
                            CREATE TABLE IF NOT EXISTS inventory(
                            product_id INTEGER PRIMARY KEY,
                            available_quantity INTEGER  NOT NULL,
                            reserved_quantity  INTEGER  NOT NULL DEFAULT 0)  
                            """))

    connection.execute(text("""
                           CREATE TABLE IF NOT EXISTS reservations(
                           reservation_id INTEGER PRIMARY KEY,
                            order_id INTEGER NOT NULL,
                            product_id INTEGER NOT NULL,
                            quantity INTEGER NOT NULL,
                            status TEXT DEFAULT 'RESERVED',
                            FOREIGN KEY (product_id) REFERENCES inventory(product_id)
                              )
                           """))
    
    connection.execute(text("""
                            INSERT OR IGNORE INTO inventory
                            (product_id, available_quantity)
                            VALUES
                            (101, 50),
                            (102, 20),
                            (103, 5)
                        """))