const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1';
async function request(path, options={}) {
  const response = await fetch(`${API_BASE}${path}`, {headers:{'Content-Type':'application/json'}, ...options});
  const data = await response.json().catch(()=>({detail:'Unexpected server response'}));
  if (!response.ok) throw new Error(data.detail || `Request failed (${response.status})`);
  return data;
}
export const createPlan = (payload) => request('/travel/plan',{method:'POST',body:JSON.stringify(payload)});
export const submitApproval = (payload) => request('/travel/approve',{method:'POST',body:JSON.stringify(payload)});
