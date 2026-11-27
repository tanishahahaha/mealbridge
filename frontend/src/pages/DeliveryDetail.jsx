import {useParams,useNavigate} from 'react-router-dom'
import {useEffect,useState} from 'react'
import {PageHeader,Card,DemoNotice,StatusBadge} from '../components/UI'
import {demoDeliveries} from '../data/demo'
import MapView from '../components/MapView'
import {MapPin,PackageCheck,Truck} from 'lucide-react'
import {api} from '../components/api'
import {useAuth} from '../context/AuthContext'
export default function DeliveryDetail(){
 const {id}=useParams(),nav=useNavigate(),{user}=useAuth();const [delivery,setDelivery]=useState(demoDeliveries.find(d=>d.id===id)||demoDeliveries[0]),[error,setError]=useState('')
 useEffect(()=>{if(!user?.demo)api.get('/deliveries').then(r=>{const found=r.data.find(d=>String(d.id)===id);if(found)setDelivery(found)}).catch(()=>{})},[id,user])
 const route=[[delivery.pickupLat,delivery.pickupLng],[delivery.dropLat,delivery.dropLng]]
 const change=async status=>{if(user?.demo){setDelivery(d=>({...d,status}));return}const numeric=String(id).replace(/\D/g,'');try{await api.patch(`/deliveries/${numeric}/status`,{status});setDelivery(d=>({...d,status}));setError('')}catch(e){setError(e?.response?.data?.detail||'Could not update delivery status')}}
 return <><PageHeader title={`Delivery ${delivery.id}`} subtitle="Pickup, drop-off and delivery progress."/><DemoNotice/><Card><div className="detail-header"><div><h2>{delivery.food}</h2><p className="muted">{delivery.plates} plates · Claim {delivery.claim}</p></div><StatusBadge status={delivery.status.replace('_',' ')}/></div><MapView height={390} route={route} points={[{id:'pick',label:'Pickup',kind:'provider',lat:delivery.pickupLat,lng:delivery.pickupLng,note:delivery.provider},{id:'drop',label:'Drop-off',kind:'ngo',lat:delivery.dropLat,lng:delivery.dropLng,note:delivery.recipient}]}/><div className="location-details"><div><MapPin className="pickup-color"/><small>Pickup</small><b>{delivery.pickup}</b><span>{delivery.provider}</span></div><div><MapPin className="drop-color"/><small>Drop-off</small><b>{delivery.drop}</b><span>{delivery.recipient}</span></div></div>{error&&<div className="form-message">{error}</div>}<div className="delivery-actions"><button className="btn-secondary" onClick={()=>change('picked_up')} disabled={delivery.status==='delivered'}><Truck size={17}/> Mark picked up</button><button className="btn-primary" onClick={()=>change('delivered')} disabled={delivery.status==='delivered'}><PackageCheck size={17}/> Mark delivered</button></div></Card></>
}
