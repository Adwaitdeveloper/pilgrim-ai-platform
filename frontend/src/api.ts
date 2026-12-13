const BASE = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'
export async function api<T=any>(path:string, options:RequestInit={}):Promise<T>{
  const res=await fetch(`${BASE}${path}`,{...options,headers:{'Content-Type':'application/json',...(options.headers||{})}})
  if(!res.ok) throw new Error((await res.text()) || `Request failed: ${res.status}`)
  return res.json()
}
