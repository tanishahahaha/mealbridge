import axios from 'axios'
export const api = axios.create({ baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000', timeout: 12000 })
let token = localStorage.getItem('mealbridge_token')
export function setApiToken(nextToken) { token = nextToken }
api.interceptors.request.use(config => { if (token) config.headers.Authorization = `Bearer ${token}`; return config })
api.interceptors.response.use(r => r, error => { if (error?.response?.status === 401 && token) { localStorage.removeItem('mealbridge_token'); localStorage.removeItem('mealbridge_user'); window.location.assign('/login') }; return Promise.reject(error) })
