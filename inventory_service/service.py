
from sqlalchemy import text
from database import engine
from fastapi import HTTPException


async def check_inventory(invent_o):
    raise HTTPException(status_code=500, detail="Simulated Inventory Error")
    with engine.begin() as connection:

        result = connection.execute(text(""" 
                                        SELECT * FROM reservations 
                                        WHERE order_id = :order_id    AND
                                        product_id     = :product_id  AND
                                        status         = 'RESERVED'     
                                         """),{
                                             "order_id"   : invent_o.order_id,
                                             "product_id" : invent_o.product_id,
                                             
                                         })
        row = result.fetchone()
        if row is not None:
            reservation_error = 'ALREADY_RESERVED'
            if row.quantity != invent_o.quantity:
                 reservation_error = 'QUANTITY_MISMATCH'
            return { "message" : reservation_error  }


        result1  = connection.execute(text("""  
                                SELECT  available_quantity,reserved_quantity FROM inventory
                                WHERE product_id = :product_id
                                """),{
                                    "product_id" : invent_o.product_id
                                })
        row = result1.fetchone()
        if row is None:
            return {"message": "PRODUCT_NOT_FOUND"}
        
        if invent_o.quantity <= row.available_quantity:
            final_avl_qaunt = row.available_quantity - invent_o.quantity
            final_resv_qaunt = row.reserved_quantity + invent_o.quantity
            connection.execute(text("""
                                   UPDATE inventory
                                   SET available_quantity = :available_quantity,
                                       reserved_quantity  = :reserved_quantity
                                    WHERE product_id = :product_id
                                   """),{
                                       "available_quantity" : final_avl_qaunt,
                                       "reserved_quantity"  : final_resv_qaunt,
                                       "product_id"         : invent_o.product_id
                                   })
            connection.execute(text("""
                           INSERT INTO reservations (order_id,product_id,quantity)
                           VALUES(:order_id,:product_id,:quantity) 
                            """),
                            {"order_id"   : invent_o.order_id,
                             "product_id" :invent_o.product_id,
                             "quantity"  :invent_o.quantity,
                            })
        else:
            return {"message": "OUT_OF_STOCK"}
        
    return {"message": "RESERVED"}

        