
from fastapi import FastAPI
from pydantic import BaseModel,Field
from service import process_order

app = FastAPI()

class OrderRequest(BaseModel):
    product_id:int = Field(gt=0)
    quantity : int = Field(gt=0)
    amount : int = Field(gt=0)

@app.post('/orders')
async def create_order(order_r: OrderRequest):
    return await process_order(order_r)

