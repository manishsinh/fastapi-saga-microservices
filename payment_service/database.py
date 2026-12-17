
from sqlalchemy import create_engine,text

DATABASE_URL = 'sqlite:///./payment.db'

engine = create_engine(DATABASE_URL,
                        connect_args={"check_same_thread" : False})

with engine.begin() as connection:
    connection.execute(text("""
                       CREATE TABLE IF NOT EXISTS payments (
                        payment_id INTEGER PRIMARY KEY,
                        order_id INTEGER NOT NULL,
                        amount INTEGER NOT NULL,
                        status TEXT NOT NULL DEFAULT 'SUCCESS' )
                    """))

    