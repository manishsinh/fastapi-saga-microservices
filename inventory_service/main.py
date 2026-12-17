
from fastapi import FastAPI
from service import check_inventory
from pydantic import BaseModel,Field

app = FastAPI()

class InvetoryRequest(BaseModel):
    order_id:int
    product_id:int
    quantity:int = Field(gt=0)


@app.post('/reserver') 
async def reserve_product_quantity(invent_o:InvetoryRequest):
    return await check_inventory(invent_o)

