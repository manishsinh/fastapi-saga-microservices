from fastapi import FastAPI,HTTPException
from sqlalchemy import text
from database import engine
import httpx
import asyncio


async def create_refund(client, payload_refund, order_id):
    payment_status = ''
    order_status = ''   
    try:
         
        ref_response = await client.post("http://127.0.0.1:8001/refund", json=payload_refund)
                                
        if ref_response.status_code == 200 and ref_response.json()['message'] == 'REFUNDED_SUCCESSFULLY':
                with engine.begin() as connection:
                    connection.execute(text("""
                                            UPDATE orders
                                            SET status = 'CANCELLED'
                                            WHERE order_id = :order_id 
                                            """),
                                            {"order_id" : order_id})
                payment_status = ref_response.json()['message'] 
                order_status = 'CANCELLED'

        elif ref_response.status_code == 500 :
             with engine.begin() as connection:
                    connection.execute(text("""
                                                    UPDATE orders
                                                    SET status = 'REFUND_PENDING'
                                                    WHERE order_id = :order_id 
                                                    """),
                                                    {"order_id" : order_id})
                                                      
             payment_status = ref_response.json()['message'] 
             order_status = 'REFUND_PENDING'

    except httpx.RequestError:
         return { "order_id": order_id,
                  "payment_status": "REFUND_FAILED",
                  "order_status": "REFUND_PENDING",
                  "message": "Unable to process the refund at the moment"
                }
         
    
    return {"payment_status" : payment_status,
                "order_status" :order_status } 


async def refund_retry(client, payload_refund, order_id):

    try:
         
        o_result = ''
        with engine.begin() as connection:

            o_result = connection.execute(text("""
                                        SELECT * FROM orders 
                                        WHERE order_id = :order_id
                                        """),{
                                            "order_id" : order_id
                                        })
                    
            row = o_result.fetchone()
                
        if row is not None and row.status == 'REFUND_PENDING':
            retry_response  = await client.post("http://127.0.0.1:8001/refund_retry", json = payload_refund )

            if retry_response.status_code == 200 and retry_response.json()['message'] == 'REFUNDED_SUCCESSFULLY':
                with engine.begin() as connection:       
                     connection.execute(text("""
                                            UPDATE orders
                                            SET status = 'CANCELLED'
                                            WHERE order_id = :order_id 
                                            """),
                                            {"order_id" : order_id})
                   
                return { "order_id": order_id,
                                       "payment_status": "REFUNDED_SUCCESSFULLY",
                                       "order_status": "CANCELLED",
                                       "message": "Refund is been provided"
                        } 
            elif retry_response.status_code == 500 : 
                return { "order_id": order_id,
                         "payment_status": "REFUND_FAILED",
                         "order_status": "REFUND_PENDING",
                         "message": "Unable to process the refund at the moment"
                        }
            elif retry_response.status_code == 200 :
                  return { "order_id": order_id,
                           "payment_status": retry_response.json()['message'],
                           "order_status": row.status,
                           "message": retry_response.json()['message']
                         }
        else:
            return { "order_id": order_id,                       
                     "order_status": "ORDER_NOT_ELIGIBLE",
                      "message": "Order is not eligible for refund"
                    }   
                
    except httpx.RequestError:
           return { "order_id": order_id,
                  "payment_status": "REFUND_FAILED",
                  "order_status": "REFUND_PENDING",
                  "message": "Unable to process the refund at the moment"
                }               

      

async def process_order(order_r):
   
    payment_response = 0
    with engine.begin() as connection:
        result = connection.execute(text("""
                           INSERT INTO orders (product_id,quantity,amount)
                           VALUES(:product_id,:quantity,:amount) RETURNING order_id, amount,status;
                            """),
                            {"product_id" :order_r.product_id,
                             "quantity"  :order_r.quantity,
                              "amount"    :order_r.amount})
        row = result.fetchone()
    
    payload = {"order_id" : row.order_id,
               "amount"   : row.amount}

    payload_inv = {"order_id" : row.order_id,
                   "product_id" :order_r.product_id,
                    "quantity"  :order_r.quantity }
    payload_refund = {}
    payment_status = ''
    order_status = ''
    async with httpx.AsyncClient() as client:
        try:
            response  = await client.post("http://127.0.0.1:8001/payment",
                        json=payload)   
            payment_response = response.status_code

            if payment_response == 500:
                  retry_count = 2
                  while retry_count and payment_response == 500:
                        await asyncio.sleep(15)
                        response  = await client.post("http://127.0.0.1:8001/payment",
                                                json=payload)
                        payment_response = response.status_code
                        retry_count  -= 1

                             
            if payment_response == 200:
                with engine.begin() as connection:

                    connection.execute(text("""
                                        UPDATE orders
                                        SET status = 'PAYMENT_SUCCESS'
                                        WHERE order_id = :order_id 
                                        """),
                                        {"order_id" : row.order_id})
                    
                    payment_status = 'PAYMENT_SUCCESS'
                    payload_refund = {"order_id" : row.order_id,
                                      "payment_id" : response.json()['payment_id'],
                                     }

            else:
                with engine.begin() as connection:
                    c_response =  connection.execute(text("""
                                                          UPDATE orders
                                                          SET status = 'CANCELLED'
                                                          WHERE order_id = :order_id 
                                                           """),
                                                         {"order_id" : row.order_id}
                                                          )
                    order_status = 'CANCELLED'
                    payment_status = 'PAYMENT_FAILED'
                                     
        except httpx.RequestError:
               with engine.begin() as connection:
              
                     connection.execute(text("""
                                              UPDATE orders
                                              SET status = 'CANCELLED'
                                              WHERE order_id = :order_id 
                                              """),
                                             {"order_id" : row.order_id})
                     payment_status = 'PAYMENT_FAILED'
                     order_status = 'CANCELLED'

    message = ''  
    try:
          
              
        if payment_response == 200 :
            async with httpx.AsyncClient() as client:
                response = await client.post('http://127.0.0.1:8002/reserver',json=payload_inv)   
                
                if response.status_code == 500:
                     i_retry_count = 2
                     while i_retry_count and response.status_code == 500:
                          await asyncio.sleep(15)
                          response = await client.post('http://127.0.0.1:8002/reserver',json=payload_inv) 
                          i_retry_count -=1

               
                
                if response.status_code == 500 :
                     ref_response = await create_refund(client,payload_refund,row.order_id)

                     if ref_response['payment_status'] == 'REFUND_FAILED':
                          return {"order_id" : row.order_id,
                                 "payment_status"   : ref_response['payment_status'],
                                 "order_status"     : ref_response['order_status'],
                                 "reservation_status":ref_response['message']  }


                     if ref_response['payment_status'] == 'REFUNDED_SUCCESSFULLY' and  ref_response['order_status'] == 'CANCELLED':
                            return {"order_id" : row.order_id,
                                 "payment_status"   : ref_response['payment_status'],
                                 "order_status"     : ref_response['order_status'],
                                 "reservation_status": "INVENTORY_SERVICE_ERROR" }
                     
                if response.status_code == 200:
                   message = response.json()['message']
                   
                if response.json()['message']=='OUT_OF_STOCK' or response.json()['message']== 'PRODUCT_NOT_FOUND' :
                     ref_response = await create_refund(client,payload_refund,row.order_id)
                     if ref_response['payment_status'] == 'REFUNDED_SUCCESSFULLY' and  ref_response['order_status'] == 'CANCELLED':
                             return {"order_id" : row.order_id,
                                     "payment_status"   : ref_response['payment_status'],
                                     "order_status"     : ref_response['order_status'],
                                     "reservation_status": message }
                if response.status_code == 200 and message == 'RESERVED':
                    with engine.begin() as connection:
                                    connection.execute(text("""
                                                                UPDATE orders
                                                                SET status = 'CONFIRMED'
                                                                WHERE order_id = :order_id 
                                                            """),
                                                        {"order_id" : row.order_id})
                                    order_status = 'CONFIRMED'
    except httpx.RequestError:
        async with httpx.AsyncClient() as client:
         ref_response = await create_refund(client,payload_refund,row.order_id)
         if ref_response['payment_status'] == 'REFUND_FAILED':
             return {"order_id" : row.order_id,
                     "payment_status"   : ref_response['payment_status'],
                     "order_status"     : ref_response['order_status'],
                     "reservation_status":ref_response['message']  }
         
         if ref_response['payment_status'] == 'REFUNDED_SUCCESSFULLY' and  ref_response['order_status'] == 'CANCELLED':
             return {"order_id" : row.order_id,
                     "payment_status"   : ref_response['payment_status'],
                     "order_status"     : ref_response['order_status'],
                     "reservation_status": "INVENTORY_SERVICE_ERROR"}


    return {"order_id" : row.order_id,
               "payment_status"   : payment_status,
               "order_status"     :order_status,
               'reservation_status': message }