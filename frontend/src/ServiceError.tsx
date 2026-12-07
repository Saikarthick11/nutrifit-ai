export function isGeminiFailure(message:string):boolean {
 return /gemini/i.test(message)&&!/GEMINI_(API_KEY|MODEL)/.test(message);
}
export function ServiceError({message,research=false,disabled=false,onRetry,onReload,context='message'}:{message:string;research?:boolean;disabled?:boolean;onRetry?:()=>void;onReload?:()=>void;context?:'message'|'label'}){
 const gemini=isGeminiFailure(message);
 const configuration=/GEMINI_(API_KEY|MODEL)/.test(message);
 const title=gemini?'The AI assistant couldn’t respond':configuration?'Chat is not configured yet':null;
 const detail=gemini?(/quota|rate limit/i.test(message)?'The AI service has reached its usage limit. Please try again later.':'Please try again in a moment.'):
  configuration?'Please contact the project administrator.':message.includes('USDA_API_KEY')?'Food lookup is not configured yet. Please contact the project administrator.':message;
 return <div role="alert" className="service-error"><div>{title&&<strong>{title}</strong>}<p>{detail}</p>{gemini&&<p className="service-error-hint">{context==='label'?'Your selected photo is still here.':'Your message is still below. Your draft hasn’t changed.'}</p>}{research&&title&&<details><summary>Technical details</summary><p>{message}</p></details>}</div>{(onRetry||onReload)&&<div className="service-error-actions">{onRetry&&<button type="button" className="secondary" disabled={disabled} onClick={onRetry}>Try again</button>}{onReload&&<button type="button" className="secondary" disabled={disabled} onClick={onReload}>Reload current entry</button>}</div>}</div>;
}
