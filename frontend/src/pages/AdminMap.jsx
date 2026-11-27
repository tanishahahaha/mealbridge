import { PageHeader, Card, DemoNotice } from '../components/UI'
import MapView from '../components/MapView'
import { demoMapPoints } from '../data/demo'
import { MapPin, Leaf, Truck, Users } from 'lucide-react'
import { useEffect,useState } from 'react'
import { api } from '../components/api'
import { useAuth } from '../context/AuthContext'
export default function AdminMap(){
 const [points,setPoints]=useState(demoMapPoints);const {user}=useAuth();useEffect(()=>{if(!user?.demo)api.get('/admin/map').then(r=>{const rows=r.data.listings.map((l,i)=>({id:`listing-${l.id}`,label:l.provider_name,kind:'provider',lat:l.lat,lng:l.lng,note:`${l.plates_remaining} plates · ${l.food_name}`}));if(rows.length)setPoints(rows)}).catch(()=>{})},[user]);
 return <><PageHeader title="Operations map" subtitle="A geographic view of the MealBridge demo network."/><DemoNotice/><div className="stats-row"><Card className="stat-card"><small>Providers</small><strong>6</strong><span><Leaf size={14}/> Seeded demo entities</span></Card><Card className="stat-card"><small>NGOs</small><strong>4</strong><span><Users size={14}/> Seeded demo entities</span></Card><Card className="stat-card"><small>Delivery partners</small><strong>3</strong><span><Truck size={14}/> Seeded demo entities</span></Card></div><Card className="map-card"><div className="section-heading"><div><h2>All active entities</h2><p className="muted">Greater Noida demo dataset</p></div></div><MapView points={points} height={500}/><div className="map-legend"><span><i className="dot green"/> Providers</span><span><i className="dot orange"/> NGOs</span><span><i className="dot blue"/> Partners</span></div></Card></>
}