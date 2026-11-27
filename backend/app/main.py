from datetime import datetime
from pathlib import Path
import os
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session
from backend.app.database import Base, engine, get_db
from backend.app.models import User, Listing, Claim, Delivery, ContactMessage
from backend.app.core.security import hash_password, verify_password, make_token
from backend.app.core.auth import current_user, require_roles
Base.metadata.create_all(bind=engine)
app=FastAPI(title='MealBridge API',version='1.0.0',description='Food surplus redistribution platform API')
origins=os.getenv('FRONTEND_ORIGIN','http://localhost:5173').split(',')
app.add_middleware(CORSMiddleware,allow_origins=origins+['http://127.0.0.1:5173'],allow_credentials=True,allow_methods=['*'],allow_headers=['*'])
class AuthPayload(BaseModel):
    name:str=''
    email:EmailStr
    password:str=Field(min_length=6)
    role:str='ngo'
    organization:str=''
class ListingPayload(BaseModel):
    food_name:str=Field(min_length=2,max_length=180)
    is_veg:bool=True
    plates_total:int=Field(gt=0)
    lat:float=28.474
    lng:float=77.504
    prepared_at:str=''
    expires_at:str=''
    pickup_start:str=''
    pickup_end:str=''
class ClaimPayload(BaseModel):
    plates:int=Field(gt=0)
class StatusPayload(BaseModel):
    status:str
class ContactPayload(BaseModel):
    name:str
    email:EmailStr
    subject:str
    message:str=Field(min_length=10)
def serialize_listing(x):
    return {'id':x.id,'name':x.food_name,'food_name':x.food_name,'provider':x.provider_name,'provider_name':x.provider_name,'veg':x.is_veg,'is_veg':x.is_veg,'plates':x.plates_remaining,'plates_total':x.plates_total,'plates_remaining':x.plates_remaining,'lat':x.lat,'lng':x.lng,'pickup':f"{x.pickup_start or 'Flexible'} – {x.pickup_end or 'Flexible'}",'expires_at':x.expires_at,'prepared_at':x.prepared_at,'status':x.status}
def serialize_claim(c,listing=None):
    return {'id':f'CL-{c.id:04d}','claim_id':c.id,'listing_id':c.listing_id,'food':listing.food_name if listing else 'Food listing','provider':listing.provider_name if listing else 'Provider','plates':c.plates,'claimed':c.created_at.isoformat() if c.created_at else '', 'status':c.status.replace('_',' ').title(),'partner':c.partner_name,'ngo':c.ngo_name}
def serialize_delivery(d,c,l):
    return {'id':f'DL-{d.id:04d}','delivery_id':d.id,'claim':f'CL-{c.id:04d}','food':l.food_name,'provider':l.provider_name,'recipient':c.ngo_name,'plates':c.plates,'pickup':f'Provider #{l.provider_id or 0}','drop':c.ngo_name,'pickupLat':l.lat,'pickupLng':l.lng,'dropLat':l.lat+0.004,'dropLng':l.lng+0.004,'status':d.status,'eta':'Estimated'}
@app.get('/')
def root(): return {'name':'MealBridge API','status':'ok','docs':'/docs'}
@app.get('/health')
def health(): return {'status':'healthy'}
@app.post('/auth/register')
def register(data:AuthPayload,db:Session=Depends(get_db)):
    if data.role not in {'provider','ngo','partner','admin'}: raise HTTPException(400,'Invalid role')
    if db.query(User).filter(User.email==data.email.lower()).first(): raise HTTPException(409,'Email already registered')
    user=User(name=data.name or data.email.split('@')[0],email=data.email.lower(),password_hash=hash_password(data.password),role=data.role,organization=data.organization)
    db.add(user);db.commit();db.refresh(user)
    token=make_token(user.id,user.role)
    return {'token':token,'user':{'id':user.id,'name':user.name,'email':user.email,'role':user.role,'organization':user.organization}}
@app.post('/auth/login')
def login(data:AuthPayload,db:Session=Depends(get_db)):
    user=db.query(User).filter(User.email==data.email.lower()).first()
    if not user or not verify_password(data.password,user.password_hash): raise HTTPException(401,'Invalid email or password')
    return {'token':make_token(user.id,user.role),'user':{'id':user.id,'name':user.name,'email':user.email,'role':user.role,'organization':user.organization}}
@app.get('/auth/me')
def me(user:User=Depends(current_user)): return {'id':user.id,'name':user.name,'email':user.email,'role':user.role,'organization':user.organization}
@app.get('/listings')
def get_listings(status:str='available',db:Session=Depends(get_db)):
    q=db.query(Listing)
    if status: q=q.filter(Listing.status==status)
    return [serialize_listing(x) for x in q.order_by(Listing.created_at.desc()).all()]
@app.post('/listings')
def create_listing(data:ListingPayload,user:User=Depends(require_roles('provider')),db:Session=Depends(get_db)):
    x=Listing(provider_id=user.id,provider_name=user.organization or user.name,food_name=data.food_name,is_veg=data.is_veg,plates_total=data.plates_total,plates_remaining=data.plates_total,lat=data.lat,lng=data.lng,prepared_at=data.prepared_at,expires_at=data.expires_at,pickup_start=data.pickup_start,pickup_end=data.pickup_end)
    db.add(x);db.commit();db.refresh(x);return serialize_listing(x)
@app.get('/provider/listings')
def provider_listings(user:User=Depends(require_roles('provider')),db:Session=Depends(get_db)):
    rows=db.query(Listing).filter(Listing.provider_id==user.id).order_by(Listing.created_at.desc()).all()
    return [serialize_listing(x) for x in rows]
@app.post('/claims/{listing_id}')
def claim_listing(listing_id:int,data:ClaimPayload,user:User=Depends(require_roles('ngo')),db:Session=Depends(get_db)):
    l=db.query(Listing).filter(Listing.id==listing_id).first()
    if not l or l.status!='available': raise HTTPException(404,'Listing unavailable')
    if data.plates>l.plates_remaining: raise HTTPException(400,'Requested quantity exceeds available plates')
    l.plates_remaining-=data.plates
    if l.plates_remaining==0:l.status='claimed'
    c=Claim(listing_id=l.id,ngo_id=user.id,ngo_name=user.organization or user.name,plates=data.plates,status='pending')
    db.add(c);db.flush(); partner=db.query(User).filter(User.role=='partner').first(); delivery=Delivery(claim_id=c.id,partner_id=partner.id if partner else None,partner_name=partner.organization or partner.name if partner else 'Unassigned',status='assigned');db.add(delivery);c.status='assigned';c.partner_name=delivery.partner_name;db.commit();db.refresh(c);return serialize_claim(c,l)
@app.get('/claims')
def get_claims(user:User=Depends(current_user),db:Session=Depends(get_db)):
    q=db.query(Claim)
    if user.role=='ngo':q=q.filter(Claim.ngo_id==user.id)
    rows=q.order_by(Claim.created_at.desc()).all()
    return [serialize_claim(c,db.query(Listing).filter(Listing.id==c.listing_id).first()) for c in rows]
@app.get('/deliveries')
def get_deliveries(user:User=Depends(current_user),db:Session=Depends(get_db)):
    q=db.query(Delivery)
    if user.role=='partner':q=q.filter(Delivery.partner_id==user.id)
    rows=[]
    for d in q.order_by(Delivery.created_at.desc()).all():
        c=db.query(Claim).filter(Claim.id==d.claim_id).first();l=db.query(Listing).filter(Listing.id==c.listing_id).first() if c else None
        if c and l:rows.append(serialize_delivery(d,c,l))
    return rows
@app.patch('/deliveries/{delivery_id}/status')
def update_delivery(delivery_id:int,data:StatusPayload,user:User=Depends(current_user),db:Session=Depends(get_db)):
    d=db.query(Delivery).filter(Delivery.id==delivery_id).first()
    if not d:raise HTTPException(404,'Delivery not found')
    if user.role not in {'partner','admin'}:raise HTTPException(403,'Partner/admin only')
    if data.status not in {'assigned','picked_up','delivered'}:raise HTTPException(400,'Invalid delivery status')
    d.status=data.status
    c=db.query(Claim).filter(Claim.id==d.claim_id).first()
    if c:c.status=data.status
    db.commit();return {'ok':True,'status':d.status}
@app.get('/admin/map')
def admin_map(user:User=Depends(require_roles('admin')),db:Session=Depends(get_db)):
    listings=db.query(Listing).all()
    return {'listings':[serialize_listing(x) for x in listings]}
@app.get('/impact')
def impact(db:Session=Depends(get_db)):
    rescued=sum(x.plates_total-x.plates_remaining for x in db.query(Listing).all())
    return {'food_plates_rescued':rescued,'meals_distributed':rescued,'deliveries':db.query(Delivery).filter(Delivery.status=='delivered').count(),'estimated_co2_kg':round(rescued*0.5,1)}
@app.post('/contact')
def contact(data:ContactPayload,db:Session=Depends(get_db)):
    x=ContactMessage(name=data.name,email=data.email,subject=data.subject,message=data.message);db.add(x);db.commit();return {'ok':True,'message':'Message received'}
@app.post('/ml/waste-risk')
def waste_risk(payload:dict):
    try:
        from ml.predict import load_model,predict_waste
        bundle=load_model('ml/risk_model.joblib')
        return predict_waste(bundle,int(payload.get('planned_plates',1)),payload.get('target_date',datetime.now().date().isoformat()),float(payload.get('leftover_last_7_avg',0)))
    except Exception as e:
        return {'risk_level':'Unavailable','error':str(e),'note':'Run the ML dataset generation and training commands to enable predictions.'}
