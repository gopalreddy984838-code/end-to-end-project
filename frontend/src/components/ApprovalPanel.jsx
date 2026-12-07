import React, {useState} from 'react';
export default function ApprovalPanel({threadId, onSubmit, loading}) {
 const [approved,setApproved]=useState('yes'); const [feedback,setFeedback]=useState('');
 return <section className="approval"><h2>Human review required</h2><p>Review the draft itinerary before the system prepares the final plan.</p><div className="choices"><label><input type="radio" checked={approved==='yes'} onChange={()=>setApproved('yes')}/> Approve</label><label><input type="radio" checked={approved==='no'} onChange={()=>setApproved('no')}/> Request changes</label></div><textarea value={feedback} onChange={e=>setFeedback(e.target.value)} placeholder="Optional feedback or changes to make..." disabled={approved==='yes'} /><button disabled={loading || (approved==='no' && !feedback.trim())} onClick={()=>onSubmit({thread_id:threadId,approved:approved==='yes',feedback})}>{loading?'Submitting...':'Submit review'}</button></section>
}
