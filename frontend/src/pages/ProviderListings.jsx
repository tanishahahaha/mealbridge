import {useEffect,useState} from 'react'
import {PageHeader,Card,StatusBadge,EmptyState,LoadingState,ErrorBanner} from '../components/UI'
import {api} from '../components/api'
import {PackagePlus,ArrowRight} from 'lucide-react'
import {Link} from 'react-router-dom'
import {useAuth} from '../context/AuthContext'
export default function ProviderListings(){const [items,setItems]=useState([]),[loading,setLoading]=useState(true),[err,setErr]=useState('');const {user}=useAuth();useEffect(()=>{if(user?.demo){setItems(JSON.parse(localStorage.getItem('mealbridge_demo_listings')||'[]'));setLoading(false);return}api.get('/provider/listings').then(r=>setItems(r.data)).catch(()=>setErr('Could not load listings from API.')).finally(()=>setLoading(false))},[user]);return <><PageHeader title="My food listings" subtitle="Manage the surplus you have shared with your community." action={<Link to="/provider/new-listing" className="btn-primary"><PackagePlus size={17}/> New listing</Link>}/>{loading?<LoadingState/>:err?<ErrorBanner message={err}/>:items.length===0?<EmptyState title="No listings yet" description="Post your first surplus listing to begin."/>:<div className="listing-grid">{items.map(x=><Card key={x.id} className="listing-card"><div className="listing-top"><span className="food-tag">{x.is_veg?'VEG':'NON-VEG'}</span><StatusBadge status={x.status}/></div><h3>{x.food_name}</h3><p className="muted">{x.plates_remaining} of {x.plates_total} plates remaining</p><div className="pickup-row"><small>Pickup</small><b>{x.pickup}</b></div></Card>)}</div>}</>
}
