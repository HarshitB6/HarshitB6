import datetime as dt, html, json, os, urllib.request, urllib.parse
U=os.getenv("GITHUB_USERNAME","HarshitB6"); T=os.getenv("GITHUB_TOKEN",""); API="https://api.github.com"
BG="#0d1117"; FG="#c9d1d9"; MUTED="#8b949e"; BLUE="#58a6ff"; GREEN="#3fb950"; BORDER="#28608b"
def esc(x): return html.escape(str(x or ""),quote=True)
def get(url,payload=None):
 b=json.dumps(payload).encode() if payload is not None else None
 h={"Accept":"application/vnd.github+json","User-Agent":"github-profile-readme"}
 if T: h["Authorization"]="Bearer "+T
 if b: h["Content-Type"]="application/json"
 with urllib.request.urlopen(urllib.request.Request(url,data=b,headers=h),timeout=30) as r: return json.load(r)
def txt(x,y,s,size=15,color=FG,weight="normal",anchor="start"): return f'<text x="{x}" y="{y}" fill="{color}" font-family="Consolas, SFMono-Regular, Liberation Mono, monospace" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{esc(s)}</text>'
def panel(cmd,w,h,body): return f'<svg xmlns="http://www.w3.org/2000/svg" width="100%" viewBox="0 0 {w} {h}" role="img" style="font-family:Consolas,monospace"><rect width="{w}" height="{h}" rx="14" fill="{BG}"/><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="13" fill="none" stroke="{BORDER}"/><circle cx="22" cy="22" r="6" fill="#ff5f56"/><circle cx="42" cy="22" r="6" fill="#ffbd2e"/><circle cx="62" cy="22" r="6" fill="#27c93f"/>{txt(88,27,U+"@github:~$ "+cmd,14,GREEN,"bold")}{body}</svg>'
def save(n,s): open(n,"w",encoding="utf-8").write(s+"\n")
u=get(f"{API}/users/{urllib.parse.quote(U)}")
r=get(f"{API}/users/{urllib.parse.quote(U)}/repos?type=owner&sort=updated&per_page=100")
r=sorted([x for x in r if not x.get("fork") and not x.get("private")],key=lambda x:(x.get("stargazers_count",0),x.get("pushed_at","")),reverse=True)
langs={}
for repo in r:
 if repo.get("size",0):
  for k,v in get(repo["languages_url"]).items(): langs[k]=langs.get(k,0)+v
ranked=sorted(langs.items(),key=lambda x:x[1],reverse=True); total=sum(langs.values()) or 1
contrib=0; days=[]; today=dt.datetime.now(dt.timezone.utc).date(); start=today-dt.timedelta(days=363)
q="query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){contributionsCollection(from:$from,to:$to){contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"
try:
 d=get("https://api.github.com/graphql",{"query":q,"variables":{"login":U,"from":start.isoformat()+"T00:00:00Z","to":today.isoformat()+"T23:59:59Z"}}); cal=d["data"]["user"]["contributionsCollection"]["contributionCalendar"]; contrib=cal["totalContributions"]; days=[x for w in cal["weeks"] for x in w["contributionDays"]]
except Exception as e: print("Contribution data unavailable",e)
# Neofetch card
art=["          .-=========-.","        .'     ___     '.","       /     .'   '.     \","      |     /  .-.  |     |","      |    |  (   )  |    |","      |     |  '-'  |     |","       \     '.___.'     /","        '.             .'","          '-._______.-'","             ||   ||","            _||___||_","              |   |","             _|   |_" ]
b=txt(30,76,U+"@github:~$ neofetch",14,BLUE,"bold")
for i,line in enumerate(art): b+=txt(30,117+i*22,line,15,GREEN)
b+=txt(420,102,U+"@github",19,BLUE,"bold")+txt(535,102,"──────────────────────────────────────",13,MUTED)
account=dt.datetime.fromisoformat(u["created_at"].replace("Z","+00:00")); age=dt.datetime.now(dt.timezone.utc)-account
fields=[("Name",u.get("name") or U),("Role",u.get("bio") or "Computer Science student"),("Uptime",f"{age.days//365} years, {(age.days%365)//30} months on GitHub"),("Languages",", ".join(k for k,v in ranked[:4]) or "Not listed")]
for i,(k,v) in enumerate(fields): b+=txt(430,137+i*25,k+":",14,BLUE,"bold")+txt(535,137+i*25,"··· "+v,14,FG)
b+=txt(430,258,"Contact",14,BLUE,"bold")+txt(535,258,"GitHub: github.com/"+U,14,FG)
b+=txt(430,298,"GitHub Stats",14,BLUE,"bold")+txt(535,298,"──────────────────────────────────",13,MUTED)
b+=txt(430,326,f"Repos: {len(r)}  |  Stars: {sum(x.get('stargazers_count',0) for x in r)}",14,FG)
b+=txt(430,351,f"Followers: {u.get('followers',0)}  |  Following: {u.get('following',0)}",14,FG)+txt(430,376,f"Contributions (year): {contrib}",14,FG)
b+=txt(30,410,U+"@github:~$",14,BLUE,"bold"); save("profile-card.svg",panel("neofetch",1000,440,b))
# Shell-style projects list
rows=txt(30,72,"$ ls ~/projects",15,FG,"bold")
for i,x in enumerate(r[:7]):
 y=116+i*45; desc=x.get("description") or ""; desc=desc[:70]+"..." if len(desc)>73 else desc
 rows+=txt(32,y,"drwx",13,GREEN)+f'<a href="{esc(x["html_url"])}">{txt(105,y,x["name"]+"/",16,BLUE,"bold")}</a>'+txt(430,y,desc,13,MUTED)+txt(960,y,"★ "+str(x.get("stargazers_count",0)),13,GREEN,"bold","end")
 if i<min(7,len(r))-1: rows+=f'<line x1="30" y1="{y+15}" x2="970" y2="{y+15}" stroke="#30363d"/>'
save("projects.svg",panel("ls ~/projects",1000,95+min(7,len(r))*45,rows))
# Live language percentages
pal=["#3572A5","#f34b7d","#e34c26","#f1e05a","#563d7c","#b07219"]; bars=txt(30,70,"$ cat languages.txt",15,FG,"bold")
for i,(k,v) in enumerate(ranked[:6]):
 y=111+i*39; p=100*v/total; bars+=txt(36,y,k,14,FG,"bold")+f'<rect x="250" y="{y-14}" width="590" height="13" rx="6" fill="#3b4149"/><rect x="250" y="{y-14}" width="{590*p/100:.1f}" height="13" rx="6" fill="{pal[i%len(pal)]}"/>'+txt(950,y,f"{p:.0f}%",13,MUTED,"normal","end")
save("languages.svg",panel("cat languages.txt",1000,85+max(1,min(6,len(ranked)))*39,bars))
# Real GitHub contribution grid
if days:
 mx=max([x["contributionCount"] for x in days] or [1]); colors=["#161b22","#0e4429","#006d32","#26a641","#39d353"]; grid=txt(30,70,"$ git log --since=26.weeks",15,FG,"bold")
 for i,x in enumerate(days):
  col,row=divmod(i,7); n=x["contributionCount"]; lvl=0 if n==0 else min(4,max(1,int(n/mx*4)+1)); grid+=f'<rect x="{30+col*16}" y="{91+row*16}" width="12" height="12" rx="3" fill="{colors[lvl]}"><title>{esc(x["date"])}: {n} contributions</title></rect>'
 grid+=txt(30,235,f"{contrib} contributions in the last year",14,FG,"bold"); streak=0
 for x in reversed(days):
  if x["contributionCount"]: streak+=1
  elif streak: break
 grid+=txt(700,117,"CURRENT",11,MUTED,"bold")+txt(700,145,f"{streak} days",22,FG,"bold"); save("contributions.svg",panel("git log --since=26.weeks",1000,270,grid))
else: save("contributions.svg",panel("git log --since=26.weeks",1000,130,txt(30,82,"Contribution data unavailable",14,MUTED)))
print(f"Updated {len(r)} repositories, {len(ranked)} languages and {contrib} yearly contributions.")
