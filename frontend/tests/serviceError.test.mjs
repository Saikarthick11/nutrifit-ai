import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import {createRequire} from 'node:module';
const require=createRequire(import.meta.url),React=require('react'),{renderToStaticMarkup}=require('react-dom/server'),ts=require('typescript');
const module={exports:{}};
vm.runInNewContext(ts.transpileModule(fs.readFileSync(new URL('../src/ServiceError.tsx',import.meta.url),'utf8'),{compilerOptions:{module:ts.ModuleKind.CommonJS,jsx:ts.JsxEmit.ReactJSX}}).outputText,{module,exports:module.exports,require});
const {ServiceError}=module.exports;
const render=props=>renderToStaticMarkup(React.createElement(ServiceError,props));
test('Gemini failure explains recovery and provides a retry action',()=>{
 const html=render({message:'Gemini took too long to respond. Please retry; your draft has not changed.',onRetry:()=>{}});
 assert.match(html,/role="alert"/);assert.match(html,/AI assistant couldn’t respond/);assert.match(html,/Your message is still below/);assert.match(html,/draft hasn’t changed/);assert.match(html,/>Try again<\/button>/);
 assert.doesNotMatch(html,/took too long/);
});
test('quota failures ask users to wait and label errors retain photo wording',()=>{
 const html=render({message:'Gemini quota or rate limit reached.',context:'label'});
 assert.match(html,/usage limit/);assert.match(html,/try again later/);assert.match(html,/selected photo is still here/);assert.doesNotMatch(html,/Your message/);
});
test('configuration and unrelated errors keep distinct messages',()=>{
 assert.match(render({message:'Set GEMINI_API_KEY in backend/.env'}),/Chat is not configured yet/);
 assert.doesNotMatch(render({message:'Set GEMINI_API_KEY in backend/.env'}),/draft hasn’t changed/);
 assert.match(render({message:'Conversation changed. Reload and try again.'}),/Conversation changed/);
});
test('research details are optional and busy recovery actions are disabled',()=>{
 const html=render({message:'Gemini access denied.',research:true,disabled:true,onRetry:()=>{}});
 assert.match(html,/<details>/);assert.match(html,/Gemini access denied/);assert.match(html,/disabled=""/);
});
