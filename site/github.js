export function githubClient(token='', fetcher=globalThis.fetch) {
  async function request(path) {
    if (!path.startsWith('/') || path.startsWith('//')) throw Error('Invalid API path');
    const headers={Accept:'application/vnd.github+json'};
    if(token) headers.Authorization=`Bearer ${token}`;
    const response=await fetcher(`https://api.github.com${path}`,{headers,cache:'no-store',credentials:'omit',redirect:'error'});
    if(!response.ok) {
      const remaining=response.headers?.get('x-ratelimit-remaining');
      throw Error(response.status===401?'The token is invalid or expired.':response.status===403 && remaining==='0'?'GitHub API rate limit reached. Try again later.':`GitHub returned HTTP ${response.status}. Check repository access and token permissions.`);
    }
    return response.json();
  }
  return {
    request,
    async profile(login) {
      if(token) return request('/user');
      if(!/^[a-z\d](?:[a-z\d-]{0,38})$/i.test(login))throw Error('Enter a valid GitHub username.');
      return request(`/users/${encodeURIComponent(login)}`);
    },
    async repos(login) {
      const all=[];for(let page=1;page<=10;page++){
        const path=token?`/user/repos?affiliation=owner,collaborator,organization_member&sort=updated&per_page=100&page=${page}`:`/users/${encodeURIComponent(login)}/repos?type=owner&sort=updated&per_page=100&page=${page}`;
        const batch=await request(path);all.push(...batch);if(batch.length<100)break;
      }return all.filter(repo=>!repo.archived);
    },
    async dashboard(fullName) {
      const parts=fullName.split('/');if(parts.length!==2 || parts.some(p=>!p))throw Error('Select a repository.');
      const base='/repos/'+parts.map(encodeURIComponent).join('/');
      const [repo,runs,commits,pulls]=await Promise.allSettled([request(base),request(base+'/actions/runs?per_page=15'),request(base+'/commits?per_page=8'),request(base+'/pulls?state=open&per_page=10')]);
      if(repo.status==='rejected')throw repo.reason;
      return {repo:repo.value,runs:runs.status==='fulfilled'?runs.value.workflow_runs:null,commits:commits.status==='fulfilled'?commits.value:null,pulls:pulls.status==='fulfilled'?pulls.value:null};
    }
  };
}
