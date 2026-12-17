
from fastapi import FastAPI
from service import process_payment,process_refund
from pydantic import BaseModel

class payment_request(BaseModel):
    order_id:int 
    amount:int

class refund_request(BaseModel):
    order_id:int
    payment_id:int

app =  FastAPI()

@app.post('/payment')
async def create_payment(payment_o:payment_request):
    return await process_payment(payment_o)


@app.post('/refund') 
async def refund_payment(ref_o:refund_request):
    return await process_refund(ref_o)

@app.post('/refund_retry')
async def refund_payment(ref_o:refund_request):
    return await process_refund(ref_o)