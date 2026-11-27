import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from backend.app.database import Base,engine,SessionLocal
from backend.app.models import User,Listing,Claim,Delivery
from backend.app.core.security import hash_password
Base.metadata.create_all(bind=engine)
db=SessionLocal()
try:
    demo=[('Demo Provider','provider@mealbridge.local','provider','Green Bowl Cafe'),('Demo NGO','ngo@mealbridge.local','ngo','Hope Community NGO'),('Demo Partner','partner@mealbridge.local','partner','Delivery Team'),('Demo Admin','admin@mealbridge.local','admin','MealBridge Admin')]
    users={}
    for name,email,role,org in demo:
        u=db.query(User).filter_by(email=email).first()
        if not u:
            u=User(name=name,email=email,password_hash=hash_password('mealbridge123'),role=role,organization=org);db.add(u);db.flush()
        users[role]=u
    if db.query(Listing).count()==0:
        listings=[Listing(provider_id=users['provider'].id,provider_name='Green Bowl Cafe',food_name='Fresh vegetable meals',is_veg=True,plates_total=28,plates_remaining=28,lat=28.474,lng=77.504,pickup_start='12:30',pickup_end='14:00',status='available'),Listing(provider_id=users['provider'].id,provider_name='Campus Kitchen',food_name='Packed lunch boxes',is_veg=False,plates_total=42,plates_remaining=42,lat=28.468,lng=77.514,pickup_start='13:00',pickup_end='14:30',status='available'),Listing(provider_id=users['provider'].id,provider_name='Daily Crust',food_name='Bread & bakery items',is_veg=True,plates_total=16,plates_remaining=16,lat=28.486,lng=77.497,pickup_start='12:00',pickup_end='13:00',status='available')]
        db.add_all(listings);db.flush()
    if db.query(Claim).count()==0:
        demo_listing=db.query(Listing).filter(Listing.food_name=='Fresh vegetable meals').first()
        if demo_listing:
            demo_listing.plates_remaining=max(0,demo_listing.plates_remaining-20)
            demo_claim=Claim(listing_id=demo_listing.id,ngo_id=users['ngo'].id,ngo_name=users['ngo'].organization,plates=20,status='picked_up',partner_name=users['partner'].organization)
            db.add(demo_claim);db.flush();db.add(Delivery(claim_id=demo_claim.id,partner_id=users['partner'].id,partner_name=users['partner'].organization,status='picked_up'))
    db.commit()
    print('Seeded demo users, listings, and a demo delivery (demo password: mealbridge123)')
finally:db.close()
