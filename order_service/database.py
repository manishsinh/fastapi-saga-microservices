from sqlalchemy import create_engine,text


DATABASE_URL = 'sqlite:///./orders.db'

engine  =  create_engine(DATABASE_URL,connect_args={"check_same_thread" : False})

with engine.begin() as connection:
    connection.execute(text(""" 
                     CREATE TABLE IF NOT EXISTS orders (
                    order_id INTEGER PRIMARY KEY,
                    product_id INTEGER NOT NULL,
                    quantity INTEGER NOT NULL,
                    amount INTEGER NOT NULL,
                    status TEXT NOT NULL DEFAULT 'PENDING'
                    )
                    """))
                  