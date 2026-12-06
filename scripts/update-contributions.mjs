import {blackhole,save} from './art.mjs';
const login=process.env.PROFILE_USERNAME || process.env.GITHUB_REPOSITORY_OWNER;
const token=process.env.GH_TOKEN;
if(!login || !token) throw new Error('Set PROFILE_USERNAME (or GITHUB_REPOSITORY_OWNER) and GH_TOKEN.');
const response=await fetch('https://api.github.com/graphql',{
  method:'POST',headers:{Authorization:`Bearer ${token}`,'Content-Type':'application/json','User-Agent':'silicon-observatory'},
  body:JSON.stringify({query:`query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount weekday}}}}}}`,variables:{login}})
});
if(!response.ok) throw new Error(`GitHub contribution query failed: HTTP ${response.status}`);
const result=await response.json();
if(result.errors || !result.data?.user) throw new Error('GitHub contribution query failed: '+JSON.stringify(result.errors || 'User not found'));
const calendar=result.data.user.contributionsCollection.contributionCalendar;
await save('black-hole.svg',blackhole(calendar.weeks.map(w=>w.contributionDays),{total:calendar.totalContributions,login}));
console.log(`Updated contribution artwork for ${login}.`);
