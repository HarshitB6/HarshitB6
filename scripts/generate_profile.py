import datetime as dt, html, json, os, urllib.request, urllib.parse
U=os.getenv("GITHUB_USERNAME","HarshitB6"); T=os.getenv("GITHUB_TOKEN",""); API="https://api.github.com"
BG="#0d1117"; FG="#c9d1d9"; MUTED="#8b949e"; BLUE="#58a6ff"; GREEN="#3fb950"
def esc(x): return html.escape(str(x or ""),quote=True)
def get(url,payload=None):
 b=json.dumps(payload).encode() if payload else None
 h={"Accept":"application/vnd.github+json","User-Agent":"profile-readme-generator"}
 if T: h["Authorization"]="Bearer "+T
 if b: h["Content-Type"]="application/json"
 with urllib.request.urlopen(urllib.request.Request(url,data=b,headers=h),timeout=30) as r: return json.load(r)
def txt(x,y,s,size=15,color=FG,weight="normal",anchor="start"): return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{esc(s)}</text>'
def svg(title,w,h,body): return f'<svg xmlns="http://www.w3.org/2000/svg" width="100%" viewBox="0 0 {w} {h}" role="img"><rect width="{w}" height="{h}" rx="12" fill="{BG}"/><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="12" fill="none" stroke="#30363d"/><circle cx="22" cy="22" r="5" fill="#ff5f56"/><circle cx="40" cy="22" r="5" fill="#ffbd2e"/><circle cx="58" cy="22" r="5" fill="#27c93f"/>{txt(78,27,title,13,GREEN,"600")}{body}</svg>'
def save(n,s): open(n,"w",encoding="utf-8").write(s+"\n")
u=get(f"{API}/users/{urllib.parse.quote(U)}")
r=get(f"{API}/users/{urllib.parse.quote(U)}/repos?type=owner&sort=updated&per_page=100")
r=sorted([x for x in r if not x.get("fork") and not x.get("private")],key=lambda x:(x.get("stargazers_count",0),x.get("pushed_at", "")),reverse=True)
b=txt(32,82,u.get("name") or U,24,BLUE,"bold")+txt(32,112,"@"+U+" · "+(u.get("bio") or "Building useful software"),15)+txt(32,160,f"Repositories  {len(r)}       Followers  {u.get('followers',0)}       Following  {u.get('following',0)}",18,FG,"600")+txt(32,222,"Updated "+dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),12,MUTED)
save("profile-card.svg",svg(U+"@github:~$ neofetch",900,260,b))
rows=""
for i,x in enumerate(r[:7]):
 y=78+i*48; desc=x.get("description") or ""; desc=desc[:69]+"..." if len(desc)>72 else desc
 rows+=f'<a href="{esc(x["html_url"])}">{txt(32,y,x["name"],16,BLUE,"600")}</a>'+txt(330,y,desc,13,MUTED)+txt(860,y,"★ "+str(x.get("stargazers_count",0)),13,GREEN,"600","end")
 if i<min(7,len(r))-1: rows+=f'<line x1="30" y1="{y+16}" x2="870" y2="{y+16}" stroke="#30363d"/>'
save("projects.svg",svg(U+"@github:~$ ls ~/projects",900,100+min(7,len(r))*48,rows))
langs={}
for x in r:
 if x.get("size",0):
  for k,v in get(x["languages_url"]).items(): langs[k]=langs.get(k,0)+v
total=sum(langs.values()) or 1; pal=["#3572A5","#f34b7d","#f1e05a","#e34c26","#563d7c","#b07219"]; bars=""
for i,(k,v) in enumerate(sorted(langs.items(),key=lambda x:x[1],reverse=True)[:6]):
 y=79+i*43; p=100*v/total; bars+=txt(32,y,k,15,FG,"600")+f'<rect x="230" y="{y-15}" width="560" height="14" rx="7" fill="#30363d"/><rect x="230" y="{y-15}" width="{560*p/100:.1f}" height="14" rx="7" fill="{pal[i%len(pal)]}"/>'+txt(860,y,f"{p:.0f}%",13,MUTED,"normal","end")
save("languages.svg",svg(U+"@github:~$ cat languages.txt",900,70+max(1,min(6,len(langs)))*43,bars))
today=dt.datetime.now(dt.timezone.utc).date(); start=today-dt.timedelta(days=363)
q="query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){contributionsCollection(from:$from,to:$to){contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"
try:
 d=get("https://api.github.com/graphql",{"query":q,"variables":{"login":U,"from":start.isoformat()+"T00:00:00Z","to":today.isoformat()+"T23:59:59Z"}}); c=d["data"]["user"]["contributionsCollection"]["contributionCalendar"]; days=[x for w in c["weeks"] for x in w["contributionDays"]]; mx=max([x["contributionCount"] for x in days] or [1]); colors=["#161b22","#0e4429","#006d32","#26a641","#39d353"]; grid=""
 for i,x in enumerate(days):
  col,row=divmod(i,7); n=x["contributionCount"]; level=0 if n==0 else min(4,max(1,int(n/mx*4)+1)); grid+=f'<rect x="{32+col*13}" y="{76+row*15}" width="10" height="10" rx="2" fill="{colors[level]}"><title>{esc(x["date"])}: {n} contributions</title></rect>'
 grid+=txt(32,218,f"{c['totalContributions']} contributions in the last year",14,FG,"600"); save("contributions.svg",svg(U+"@github:~$ git log --since=1y",900,245,grid))
except Exception as e:
 save("contributions.svg",svg(U+"@github:~$ git log --since=1y",900,125,txt(32,82,"Contribution calendar unavailable: check workflow logs.",14,MUTED))); print("Contribution calendar unavailable:",e)
print(f"Generated profile cards for {U}.")
