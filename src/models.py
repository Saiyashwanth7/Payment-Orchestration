from .database import Base
from sqlalchemy import String,Integer,Column,ForeignKey

class users(Base):
    __tablename__="user"
    id=Column(Integer,primary_key=True)
    upi_id=Column(Integer,unique=True)
    phone_number=Column(String,unique=True)
    name=Column(String)
    
class Transactions:
    __tablename__="transactions"
    id=Column(Integer,primary_key=True)
    upi_id=Column(Integer,ForeignKey('user.id'))
    receiver_upi_id=Column(Integer,ForeignKey('user.id'))
    transaction_value=Column(Integer,default=0)
    
        
    