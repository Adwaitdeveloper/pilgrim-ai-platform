const BASE = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/$/, '')
const url = (path: string) => `${BASE}${path}`

export async function api<T=any>(path:string, options:RequestInit={}):Promise<T>{
  const headers = options.body instanceof FormData
    ? options.headers
    : {'Content-Type':'application/json',...(options.headers||{})}
  const res=await fetch(url(path),{...options,headers})
  if(!res.ok) throw new Error((await res.text()) || `Request failed: ${res.status}`)
  return res.json()
}

export async function upload<T=any>(path:string, form:FormData):Promise<T>{
  const res=await fetch(url(path),{method:'POST',body:form})
  if(!res.ok) throw new Error((await res.text()) || `Upload failed: ${res.status}`)
  return res.json()
}

export function downloadUrl(path:string){ return url(path) }
