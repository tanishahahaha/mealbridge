import { createContext, useContext, useState } from 'react'
import { api, setApiToken } from '../components/api'
const AuthContext = createContext(null)
const saved = (()=>{try{return JSON.parse(localStorage.getItem('mealbridge_user')||'null')}catch{return null}})()
export function AuthProvider({ children }) {
  const [user,setUser]=useState(saved)
  const login=async (credentials)=>{const {data}=await api.post('/auth/login',credentials);localStorage.setItem('mealbridge_user',JSON.stringify(data.user));localStorage.setItem('mealbridge_token',data.token);setApiToken(data.token);setUser(data.user);return data}
  const register=async (details)=>{const {data}=await api.post('/auth/register',details);localStorage.setItem('mealbridge_user',JSON.stringify(data.user));localStorage.setItem('mealbridge_token',data.token);setApiToken(data.token);setUser(data.user);return data}
  const logout=()=>{localStorage.removeItem('mealbridge_user');localStorage.removeItem('mealbridge_token');setApiToken(null);setUser(null)}
  if(saved&&!localStorage.getItem('mealbridge_token')) setApiToken(null)
  return <AuthContext.Provider value={{user,setUser,login,register,logout}}>{children}</AuthContext.Provider>
}
export const useAuth = () => useContext(AuthContext)
