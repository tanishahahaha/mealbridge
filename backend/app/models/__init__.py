from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.sql import func
from backend.app.database import Base
class User(Base):
    __tablename__='users'
    id=Column(Integer,primary_key=True,index=True)
    name=Column(String(120),nullable=False)
    email=Column(String(180),unique=True,index=True,nullable=False)
    password_hash=Column(String(255),nullable=False)
    role=Column(String(30),nullable=False)
    organization=Column(String(180),default='')
    created_at=Column(DateTime(timezone=True),server_default=func.now())
class Listing(Base):
    __tablename__='listings'
    id=Column(Integer,primary_key=True,index=True)
    provider_id=Column(Integer,ForeignKey('users.id'),nullable=True)
    provider_name=Column(String(180),default='Demo Food Provider')
    food_name=Column(String(180),nullable=False)
    is_veg=Column(Boolean,default=True)
    plates_total=Column(Integer,nullable=False)
    plates_remaining=Column(Integer,nullable=False)
    lat=Column(Float,default=28.474)
    lng=Column(Float,default=77.504)
    prepared_at=Column(String(40),default='')
    expires_at=Column(String(40),default='')
    pickup_start=Column(String(40),default='')
    pickup_end=Column(String(40),default='')
    status=Column(String(30),default='available')
    created_at=Column(DateTime(timezone=True),server_default=func.now())
class Claim(Base):
    __tablename__='claims'
    id=Column(Integer,primary_key=True,index=True)
    listing_id=Column(Integer,ForeignKey('listings.id'),nullable=False)
    ngo_id=Column(Integer,ForeignKey('users.id'),nullable=True)
    ngo_name=Column(String(180),default='Demo NGO')
    plates=Column(Integer,nullable=False)
    status=Column(String(30),default='pending')
    partner_name=Column(String(180),default='Awaiting assignment')
    created_at=Column(DateTime(timezone=True),server_default=func.now())
class Delivery(Base):
    __tablename__='deliveries'
    id=Column(Integer,primary_key=True,index=True)
    claim_id=Column(Integer,ForeignKey('claims.id'),nullable=False)
    partner_id=Column(Integer,ForeignKey('users.id'),nullable=True)
    partner_name=Column(String(180),default='Demo delivery partner')
    status=Column(String(30),default='assigned')
    created_at=Column(DateTime(timezone=True),server_default=func.now())
class ContactMessage(Base):
    __tablename__='contact_messages'
    id=Column(Integer,primary_key=True)
    name=Column(String(120),nullable=False)
    email=Column(String(180),nullable=False)
    subject=Column(String(180),nullable=False)
    message=Column(Text,nullable=False)
    created_at=Column(DateTime(timezone=True),server_default=func.now())
