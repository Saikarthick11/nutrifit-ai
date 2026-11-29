const formatDate=(value:string)=>new Intl.DateTimeFormat('en-US',{month:'short',day:'numeric',year:'numeric',timeZone:'UTC'}).format(new Date(value+'T12:00:00Z'));
const number=(value:string)=>Number(value).toLocaleString('en-US',{maximumFractionDigits:1});
export function AnswerCard({text}:{text:string}){
 const chunks=text.split('\n\nPrevious period\n');
 const periods=chunks.map(chunk=>{
  const lines=chunk.split('\n');const dates=lines[0].match(/^(\d{4}-\d{2}-\d{2}) to (\d{4}-\d{2}-\d{2})$/);
  if(!dates)return null;
  const coverage=lines.find(l=>l.startsWith('Meals logged on '));
  return {dates:dates[1]===dates[2]?formatDate(dates[1]):`${formatDate(dates[1])} – ${formatDate(dates[2])}`,coverage:coverage?.split('. ')[0],lines:lines.slice(1).filter(l=>l!==coverage)};
 });
 if(periods.some(p=>!p))return <div className="bubble assistant">{text}</div>;
 const compare=periods.length>1;
 const firstMetric=periods[0]!.lines[0]?.match(/^(Calories|Protein|Carbs|Fat):/);
 return <article className="answer-card"><header><span className="answer-emblem" aria-hidden="true">{compare?'⇄':'✦'}</span><div><span className="answer-kicker">YOUR SAVED RECORDS</span><h3>{firstMetric?`${firstMetric[1]} ${compare?'comparison':'snapshot'}`:compare?'Your periods compared':'Your summary'}</h3></div></header><div className={'answer-periods'+(compare?' is-comparison':'')}>{periods.map((p,i)=><section className="answer-period" key={i}><span className="period-label">{compare?(i?'Previous period':'Selected period'):'Selected dates'}</span><p className="period-date">{p!.dates}</p><div className="answer-facts">{p!.lines.map((line,j)=>{
 const metric=line.match(/^(Calories|Protein|Carbs|Fat): ([\d.]+) (g|kcal) recorded(.*)$/);
 return metric?<div className="answer-metric" key={j}><span>{metric[1]}</span><div><strong>{number(metric[2])}</strong> <span>{metric[3]}</span></div><small>{metric[4].includes('partial')?`Incomplete total ${metric[4]}`:'Recorded total'}</small></div>:<p className="answer-detail" key={j}>{line}</p>;
 })}</div>{p!.coverage&&<div className="answer-coverage"><span aria-hidden="true">◷</span>{p!.coverage.replace('Meals logged on ','Logged on ')}</div>}</section>)}</div>{periods.some(p=>p!.coverage)&&<p className="answer-footnote">Based on confirmed meals. Days without logs aren’t counted as zero intake.</p>}</article>;
}
