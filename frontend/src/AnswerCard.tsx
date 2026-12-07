const dateFormat=(value:string,weekday=false)=>new Intl.DateTimeFormat('en-US',{...(weekday?{weekday:'short' as const}:{}),month:'short',day:'numeric',year:weekday?undefined:'numeric',timeZone:'UTC'}).format(new Date(value+'T12:00:00Z'));
const number=(value:string|number)=>Number(value).toLocaleString('en-US',{maximumFractionDigits:1});
const title=(value:string)=>value.replace(/\b\w/g,c=>c.toUpperCase());
const readable=(value:string)=>value.replace(/(\d+) (logged )?(workout|meal|food|day)\(s\)/g,(_,n,logged,word)=>`${n} ${logged??''}${word}${Number(n)===1?'':'s'}`).replace(/\b\d{4}-\d{2}-\d{2}\b/g,d=>dateFormat(d));
function parsePeriod(chunk:string){
 const lines=chunk.split('\n').filter(Boolean);
 const dates=lines.shift()?.match(/^(\d{4}-\d{2}-\d{2}) to (\d{4}-\d{2}-\d{2})(?: · (.+))?$/);
 if(!dates)return null;
 const activities=lines.find(l=>l.startsWith('Activities: '))?.slice(12).replace(/\.$/,'');
 const workout=lines.find(l=>/^\d+ recorded workout\(s\),/.test(l))?.match(/^(\d+) recorded workout\(s\), (.+)\.$/);
 const minutes=workout?.[2].match(/^([\d.]+) (known )?minutes total$/);
 const days=lines.find(l=>l.startsWith('Logged on '))?.match(/^Logged on (\d+) day\(s\)\.$/);
 const coverage=lines.find(l=>l.startsWith('Meals logged on '));
 const footnote=lines.find(l=>l.startsWith('Based on confirmed entries.'));
 const rows=lines.flatMap(line=>{
  const match=line.match(/^\w+, (\d{4}-\d{2}-\d{2}): (.+), ([\d.]+ minutes(?: \(partial\))?|duration unavailable)\.$/);
  return match?[{line,date:match[1],name:match[2],duration:match[3]}]:[];
 });
 const metrics=lines.flatMap(line=>{const m=line.match(/^(Calories|Protein|Carbs|Fat): ([\d.]+) (g|kcal) recorded(.*)$/);return m?[{line,label:m[1],value:m[2],unit:m[3],partial:m[4].includes('partial'),note:m[4]}]:[];});
 const ranking=lines.find(l=>l.startsWith('Highest recorded '))?.match(/^Highest recorded (calories|protein|carbs|fat): ([\d.]+) (g|kcal) on (.+)\.$/);
 const handled=new Set([coverage,footnote,...rows.map(r=>r.line),...metrics.map(m=>m.line)]);
 if(activities)handled.add('Activities: '+activities+'.');
 if(workout)handled.add(workout[0]);
 if(days)handled.add(days[0]);
 if(ranking)handled.add(ranking[0]);
 return {dates:dates[1]===dates[2]?dateFormat(dates[1]):`${dateFormat(dates[1])} – ${dateFormat(dates[2])}`,mealType:dates[3],activities,workout,minutes,days,coverage,footnote,rows,metrics,ranking,remaining:lines.filter(l=>!handled.has(l))};
}
export function AnswerCard({text}:{text:string}){
 const periods=text.split('\n\nPrevious period\n').map(parsePeriod);
 if(periods.some(p=>!p))return <div className="bubble assistant">{text}</div>;
 const first=periods[0]!;const compare=periods.length>1;
 const heading=first.workout&&first.metrics.length?'Your journal summary':first.workout?(first.activities?title(first.activities):'Your workouts'):first.ranking?`Highest ${first.ranking[1]} day`:first.mealType?`${first.mealType} summary`:first.metrics.length===1?`${first.metrics[0].label} ${compare?'comparison':'total'}`:compare?'Your periods compared':'Your journal summary';
 return <article className="answer-card answer-readable"><header><span className="answer-emblem" aria-hidden="true">{compare?'⇄':first.workout?'◷':'✦'}</span><div><h3>{heading}</h3><p className="answer-subtitle">{compare?'Two periods, side by side':'From your saved journal'}</p></div></header><div className={'answer-periods'+(compare?' is-comparison':'')}>{periods.map((value,i)=>{
 const p=value!;
 return <section className="answer-period" key={i} aria-label={compare?(i?'Previous period':'Selected period'):'Answer details'}>{compare&&<span className="period-label">{i?'Previous period':'Selected period'}</span>}<p className="period-date">{p.dates}{p.mealType&&<span> · {p.mealType}</span>}</p>
 {p.workout&&<div className={'answer-stats'+(!p.days?' two-stats':'')}><div><strong>{p.workout[1]}</strong><span>{p.workout[1]==='1'?'session':'sessions'}</span></div><div><strong>{p.minutes?number(p.minutes[1]):'—'}</strong><span>{p.minutes?.[2]?'known minutes':p.minutes?'minutes total':'duration unavailable'}</span></div>{p.days&&<div><strong>{p.days[1]}</strong><span>{p.days[1]==='1'?'active day':'active days'}</span></div>}</div>}
 {!!p.rows.length&&<ul className="answer-activities">{p.rows.map((r,j)=><li key={j}><time dateTime={r.date}>{dateFormat(r.date,true)}</time><span>{title(r.name)}</span><strong>{r.duration==='duration unavailable'?'Duration unknown':r.duration.replace(/([\d.]+) minutes/,(_,n)=>number(n)+' min')}</strong></li>)}</ul>}
 {p.ranking&&<div className="answer-ranking"><span>Highest recorded {p.ranking[1]}</span><p><strong>{number(p.ranking[2])}</strong> {p.ranking[3]}</p><div>{p.ranking[4].split(', ').map(d=><time dateTime={d} key={d}>{dateFormat(d,true)}</time>)}</div></div>}
 {!!p.metrics.length&&<div className="answer-nutrients">{p.metrics.map(m=><div className="answer-metric" key={m.label}><span>{m.label}</span><div><strong>{number(m.value)}</strong> <span>{m.unit}</span></div><small>{m.partial?'Available total':'Recorded total'}</small></div>)}</div>}
 {p.metrics.some(m=>m.partial)&&<details className="answer-note answer-data-note"><summary>Some nutrition values are missing</summary><p>These totals include available values only.</p>{p.metrics.filter(m=>m.partial).map(m=><p key={m.label}>{m.label}: {readable(m.note.replace(/^\s*[.(]|\)\.$/g,''))}</p>)}</details>}
 <div className="answer-facts">{p.remaining.map((line,j)=>{
  const meal=line.match(/^(\d{4}-\d{2}-\d{2})(?: · (Breakfast|Lunch|Dinner|Snack))?: (.+)\.$/);
  if(meal)return <div className="answer-meal" key={j}><span>{dateFormat(meal[1],true)}{meal[2]&&' · '+meal[2]}</span><p>{meal[3]}</p></div>;
  if(line.startsWith('Note: '))return <details className="answer-note" key={j}><summary>Meal note</summary><p>{line.slice(6)}</p></details>;
  const count=line.match(/^(\d+) saved meal\(s\)\.$/);
  if(count)return <p className="answer-count" key={j}>{count[1]==='0'?'No meals saved':`${count[1]} saved ${count[1]==='1'?'meal':'meals'}`}</p>;
  const warning=/missing|incomplete|unavailable|not zero/.test(line);
  return <p className={warning?'answer-notice':'answer-detail'} key={j}>{readable(line)}</p>;
 })}</div>
 {p.coverage&&<p className="answer-coverage">{readable(p.coverage.split('. ')[0].replace('Meals logged on ','Meals saved on '))}</p>}
 {(p.footnote||p.coverage)&&<details className="answer-note answer-limits"><summary>About these totals</summary><p>{p.footnote||'Only confirmed meals are counted. Days without logs do not mean zero intake.'}</p></details>}
 </section>;
 })}</div></article>;
}
