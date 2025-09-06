from fastapi import FastAPI
from payment_providers import *
from database import engine
from models import Base

Base.metadata.create_all(bind=engine)

app=FastAPI()

@app.get('/')
async def health():
    return {"Status":"Alive"}

@app.post("/payment")
async def transaction_init(payment_request:PaymentRequest):
    return {"Message":f"{payment_request.payment_method}"}