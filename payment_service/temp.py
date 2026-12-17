from database import engine
from sqlalchemy import text

with engine.connect() as connection:
    result = connection.execute(text("""
        SELECT * FROM payments

    """))
    print(result.fetchall())

