
from sqlalchemy import text
from database import engine
from fastapi import HTTPException

async def process_payment(payment_o):
   
    with engine.begin() as connection:
      
       result = connection.execute(text("""
                                      SELECT * FROM payments
                                      WHERE order_id = :order_id  AND                                
                                      status = 'SUCCESS'
                                       """),{
                                          "order_id" : payment_o.order_id,
                                       })
       row = result.fetchone()

       if row is not None:
          payment_error = "ALREADY_PAID"
          if row.amount != payment_o.amount:
             payment_error = 'AMOUNT_MISMATCH'

          if payment_error == "ALREADY_PAID":
             return {
                    "message": payment_error,
                    "payment_id": row.payment_id
                }
          
          return { "message" : payment_error}
    
       result1 = connection.execute(text("""
                           INSERT INTO payments(order_id,amount)
                           values(:order_id,:amount) RETURNING payment_id,order_id,status;
        
                          """),
                          {"order_id" : payment_o.order_id,
                           "amount"   : payment_o.amount 
                           })
        
       row = result1.fetchone()

    return { "payment_id" : row.payment_id ,
            "order_id" :  row.order_id,
             "status" : row.status }

async def process_refund(ref_o):
   with engine.begin() as connection:
      result = connection.execute(text("""
                             SELECT * FROM payments
                             WHERE payment_id =:payment_id AND
                             order_id =:order_id 

                             """),
                             {"payment_id" : ref_o.payment_id,
                              "order_id" : ref_o.order_id})
      row = result.fetchone()
      if row is None:
         return {"message": "PAYMENT_NOT_FOUND"}
      if row.status == 'REFUNDED':
         return {"message": "ALREADY_REFUNDED"}
      if row.status != 'SUCCESS':
         return {'message' : 'REFUND_NOT_ALLOWED'}
      
 
      connection.execute(text("""
                                          UPDATE payments
                                          SET status = 'REFUNDED'
                                          WHERE payment_id = :payment_id AND
                                          order_id = :order_id RETURNING status;
                                          """),
                                           {"payment_id" : ref_o.payment_id,
                                            "order_id" : ref_o.order_id}
                                       )
      return {'message' : 'REFUNDED_SUCCESSFULLY'}

            