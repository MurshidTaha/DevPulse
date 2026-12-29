import test from 'node:test';
import assert from 'node:assert/strict';
import {githubClient} from '../site/github.js';
test('each account is scoped and private authentication stays in request headers',async()=>{
 const calls=[];const fetcher=async(url,options)=>{calls.push([url,options]);const p=new URL(url).pathname;return Response.json(p==='/user'?{login:'alice'}:p==='/user/repos'?[{full_name:'alice/private',private:true}]:p==='/users/bob'?{login:'bob'}:p==='/users/bob/repos'?[{full_name:'bob/public'}]:p.endsWith('/runs')?{workflow_runs:[]}:p.endsWith('/commits')||p.endsWith('/pulls')?[]:{full_name:'alice/private',open_issues_count:0});};
 const privateClient=githubClient('synthetic-token',fetcher);assert.equal((await privateClient.profile('')).login,'alice');assert.equal((await privateClient.repos('alice'))[0].full_name,'alice/private');assert.equal((await privateClient.dashboard('alice/private')).repo.full_name,'alice/private');
 const publicClient=githubClient('',fetcher);assert.equal((await publicClient.profile('bob')).login,'bob');assert.equal((await publicClient.repos('bob'))[0].full_name,'bob/public');
 assert.ok(calls.slice(0,6).every(([url,opts])=>url.startsWith('https://api.github.com/')&&opts.headers.Authorization==='Bearer synthetic-token'));assert.ok(calls.slice(6).every(([,opts])=>!opts.headers.Authorization));
 await assert.rejects(publicClient.profile('../bad'));
});
test('partial access failures preserve repository overview',async()=>{const client=githubClient('',async url=>new URL(url).pathname.endsWith('/runs')?new Response('',{status:403}):Response.json(new URL(url).pathname.endsWith('/commits')||new URL(url).pathname.endsWith('/pulls')?[]:{full_name:'bob/repo'}));const result=await client.dashboard('bob/repo');assert.equal(result.runs,null);assert.equal(result.repo.full_name,'bob/repo');});
