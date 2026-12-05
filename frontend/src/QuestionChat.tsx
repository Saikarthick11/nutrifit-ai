import { useEffect, useRef, useState } from 'react';
import { api } from './data';
import { AnswerCard } from './AnswerCard';
type Answer={reply:string;context:unknown;source:string|null};
type Thread={messages:{role:string;content:string;source?:string|null}[];context:unknown};
export function QuestionChat({scope,onSource}:{scope:'questions'|'weekly';onSource:()=>void}){
 const [threads,setThreads]=useState<Record<string,Thread>>({questions:{messages:[],context:null},weekly:{messages:[],context:null}});
 const [texts,setTexts]=useState<Record<string,string>>({questions:'',weekly:''});
 const [pending,setPending]=useState<string|null>(null),[errors,setErrors]=useState<Record<string,string>>({});
 const lock=useRef(false),end=useRef<HTMLDivElement>(null),input=useRef<HTMLTextAreaElement>(null);
 const thread=threads[scope],text=texts[scope],weekly=scope==='weekly';
 useEffect(()=>{end.current?.scrollIntoView({block:'nearest'});},[scope,thread.messages.length,pending]);
 async function send(){if(lock.current||!text.trim())return;lock.current=true;setPending(scope);setErrors(e=>({...e,[scope]:''}));
  try{const result=await api<Answer>('/answers',{scope,text:text.trim(),context:thread.context});setThreads(t=>({...t,[scope]:{context:result.context,messages:[...t[scope].messages,{role:'user',content:text.trim()},{role:'assistant',content:result.reply,source:result.source}]}}));setTexts(t=>({...t,[scope]:''}));}
  catch(e){setErrors(t=>({...t,[scope]:e instanceof Error?e.message:'Unable to answer. Please retry.'}));}
  finally{lock.current=false;setPending(null);}
 }
 return <section className="panel chat-panel" aria-label={weekly?'Weekly insights chat':'Journal questions chat'}><div className="chat-heading"><span className="assistant-icon" aria-hidden="true">{weekly?'◷':'✦'}</span><div><h2>{weekly?'Your week, in a few words':'Ask your journal'}</h2><p>Answers from confirmed records · {weekly?'Last 7 days by default':'Today by default'}</p></div><button className="icon-button" disabled={!!pending} onClick={()=>{setThreads(t=>({...t,[scope]:{messages:[],context:null}}));setErrors(t=>({...t,[scope]:''}));setTexts(t=>({...t,[scope]:''}));}}>New chat</button></div>
 <div className="messages" aria-live="polite">{!thread.messages.length&&<div className="welcome"><h3>{weekly?'What would you like to know about your week?':'What would you like to know?'}</h3><p>Ask for a short summary here. Your full records are still available anytime.</p>{(weekly?['Summarize my last 7 days','Compare my protein with the previous week','Which day had the most logged calories?','Which days did I do weight training this week?','Which days did I run this week?']:['How much protein did I log today?','What did I eat yesterday?','How long did I exercise today?']).map(example=><button className="example" key={example} disabled={!!pending} onClick={()=>{setTexts(t=>({...t,[scope]:example}));input.current?.focus();}}>{example}</button>)}</div>}{thread.messages.map((m,i)=><div key={i} className={'message-row '+m.role}><div className="message-body"><span className="message-author">{m.role==='user'?'You':'NutriFit'}</span>{m.role==='assistant'?<AnswerCard text={m.content}/>:<div className="bubble user">{m.content}</div>}{m.source&&<button className="answer-source" onClick={onSource}>From {m.source} · View full data ↗</button>}</div></div>)}{pending===scope&&<p role="status">Reading your saved records…</p>}<div ref={end}/></div>
 {errors[scope]&&<p className="error" role="alert">{errors[scope]} Your question is kept below so you can retry.</p>}
 <form className="composer" onSubmit={e=>{e.preventDefault();void send();}}><label className="sr-only" htmlFor="question-message">Ask about your saved records</label><textarea id="question-message" ref={input} rows={2} value={text} maxLength={2000} disabled={!!pending} placeholder={weekly?'Ask about your week…':'Ask about your meals, nutrition or workouts…'} onChange={e=>setTexts(t=>({...t,[scope]:e.target.value}))} onKeyDown={e=>{if(e.key==='Enter'&&!e.shiftKey&&!e.nativeEvent.isComposing){e.preventDefault();void send();}}}/><div className="composer-bottom"><small>Read-only answers · Specify a date or ask a follow-up</small><button disabled={!!pending||!text.trim()}>Send →</button></div></form></section>;
}
