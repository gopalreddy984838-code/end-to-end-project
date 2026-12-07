import React, {useState} from 'react';
import {Compass, Plane, Hotel, CloudSun, Wallet, Map, Sparkles} from 'lucide-react';
import {createPlan,submitApproval} from '../services/api';
import ResultSection from '../components/ResultSection';
import ApprovalPanel from '../components/ApprovalPanel';
const agents=[['flight_agent','Flights',Plane],['hotel_agent','Hotels',Hotel],['weather_agent','Weather',CloudSun],['budget_agent','Budget',Wallet],['itinerary_agent','Itinerary',Map]];
export default function Planner(){
 const [query,setQuery]=useState('Plan a 7-day Japan trip under INR 200000. Include flights, budget hotels, weather and sightseeing.');
 const [userId,setUserId]=useState('guest'); const [data,setData]=useState(null); const [busy,setBusy]=useState(false); const [error,setError]=useState('');
 async function plan(){setBusy(true);setError('');try{setData(await createPlan({user_id:userId,query}));}catch(e){setError(e.message);}finally{setBusy(false);}}
 async function approve(payload){setBusy(true);setError('');try{setData(await submitApproval(payload));}catch(e){setError(e.message);}finally{setBusy(false);}}
 const result=data?.result||{}; const approval=result.approval;
 return <main className="shell"><header className="topbar"><div className="brand"><span className="brand-icon"><Compass size={22}/></span><div><strong>Waypoint AI</strong><small>Multi-agent travel planner</small></div></div><span className="status"><i/> AI planning workspace</span></header>
 <section className="hero"><div className="eyebrow"><Sparkles size={15}/> SUPERVISOR-LED TRAVEL RESEARCH</div><h1>Your next trip,<br/><em>thoughtfully planned.</em></h1><p>Coordinate flight, hotel, weather and budget specialists into one itinerary — with you in control.</p></section>
 <section className="planner-card"><div className="section-heading"><div><span className="step">01 / YOUR TRIP</span><h2>Where would you like to go?</h2></div></div><label className="field-label">TRAVEL REQUEST</label><textarea className="query" value={query} onChange={e=>setQuery(e.target.value)} placeholder="Tell us your destination, dates, budget and preferences..."/><div className="form-footer"><label className="user-field">SESSION ID <input value={userId} onChange={e=>setUserId(e.target.value)} /></label><button className="primary" onClick={plan} disabled={busy || query.trim().length<8}>{busy?'Planning your trip...':'Build my itinerary'} <Sparkles size={17}/></button></div>{error&&<p className="error">{error}</p>}</section>
 {data&&<><section className="workflow"><div className="workflow-head"><div><span className="step">02 / AGENT WORKFLOW</span><h2>Research workspace</h2></div><span className={`pill ${data.status}`}>{data.status.replace('_',' ')}</span></div><div className="agent-grid">{agents.map(([id,label,Icon])=><div className={`agent ${result.selected_agents?.includes(id)?'active':''}`} key={id}><Icon size={19}/><span>{label}</span><small>{result.selected_agents?.includes(id)?'Selected':'Not selected'}</small></div>)}</div>{result.supervisor_reasoning&&<p className="reasoning">{result.supervisor_reasoning}</p>}</section>
 <section className="results"><span className="step">03 / TRAVEL RESEARCH</span><h2>Specialist findings</h2><div className="result-grid"><ResultSection title="Flight research">{result.flight_results}</ResultSection><ResultSection title="Accommodation">{result.hotel_results}</ResultSection><ResultSection title="Weather outlook">{result.weather_results}</ResultSection><ResultSection title="Budget assessment">{result.budget_results}</ResultSection></div><ResultSection title="Draft itinerary">{approval?.draft_itinerary||result.itinerary}</ResultSection></section>
 {data.status==='awaiting_approval'&&<ApprovalPanel threadId={data.thread_id} onSubmit={approve} loading={busy}/>}
 {result.final_response&&<section className="final"><span className="step">04 / FINAL PLAN</span><h2>Your travel plan</h2><div className="result-content">{result.final_response}</div></section>}</>}
 <footer>Waypoint AI <span>Research assistance only · Verify prices and availability before booking</span></footer></main>
}
