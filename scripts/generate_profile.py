import datetime as dt, html, json, os, urllib.request, urllib.parse
from io import BytesIO
from PIL import Image, ImageOps
U=os.getenv("GITHUB_USERNAME","HarshitB6"); T=os.getenv("GITHUB_TOKEN",""); API="https://api.github.com"
BG="#0d1117"; FG="#d7e0e8"; MUTED="#8b949e"; BLUE="#58a6ff"; GREEN="#3fb950"; BORDER="#2b628b"
def esc(x): return html.escape(str(x or ""),quote=True)
def get(url,payload=None):
 b=json.dumps(payload).encode() if payload is not None else None
 h={"Accept":"application/vnd.github+json","User-Agent":"github-profile-readme"}
 if T: h["Authorization"]="Bearer "+T
 if b: h["Content-Type"]="application/json"
 with urllib.request.urlopen(urllib.request.Request(url,data=b,headers=h),timeout=30) as r: return json.load(r)
def txt(x,y,s,size=15,color=FG,weight="normal",anchor="start"): return f'<text x="{x}" y="{y}" fill="{color}" font-family="monospace" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{esc(s)}</text>'
def panel(cmd,w,h,body): return f'<svg xmlns="http://www.w3.org/2000/svg" width="100%" viewBox="0 0 {w} {h}" role="img" style="font-family:monospace"><rect width="{w}" height="{h}" rx="14" fill="{BG}"/><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="13" fill="none" stroke="{BORDER}"/><rect x="2" y="2" width="{w-4}" height="40" rx="12" fill="#171d23"/><circle cx="22" cy="22" r="6" fill="#ff5f56"/><circle cx="42" cy="22" r="6" fill="#ffbd2e"/><circle cx="62" cy="22" r="6" fill="#27c93f"/>{body}</svg>'
def neon_panel(w,h,body): return f'<svg xmlns="http://www.w3.org/2000/svg" width="100%" viewBox="0 0 {w} {h}" role="img" style="font-family:monospace"><rect width="{w}" height="{h}" rx="14" fill="{BG}"/><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="13" fill="none" stroke="{BORDER}"/>{body}</svg>'
def save(n,s): open(n,"w",encoding="utf-8").write(s+"\n")
def avatar_ascii(url):
 try:
  req=urllib.request.Request(url+"&s=512",headers={"User-Agent":"github-profile-readme"})
  with urllib.request.urlopen(req,timeout=30) as r: im=Image.open(BytesIO(r.read())).convert("L")
  im=ImageOps.fit(im,(60,42)); im=ImageOps.autocontrast(im,cutoff=2)
  glyphs=" .,:;irsXA253hMHGS#9B&@"; shades=["#052e16","#064e3b","#087f48","#15803d","#16a34a","#22c55e","#39d353","#8cff9c"]; lines=[]
  for y in range(im.height):
   line=""
   for x in range(im.width):
    v=im.getpixel((x,y)); level=min(7,v//32); char=glyphs[min(len(glyphs)-1,v*(len(glyphs)-1)//256)]; line+=f'<tspan fill="{shades[level]}">{esc(char)}</tspan>'
   lines.append(line)
  return lines
 except Exception as e:
  print("Avatar unavailable:",e)
  return [esc("HarshitB6")]
u=get(f"{API}/users/{urllib.parse.quote(U)}")
r=get(f"{API}/users/{urllib.parse.quote(U)}/repos?type=owner&sort=updated&per_page=100")
r=[x for x in r if not x.get("fork") and not x.get("private")]
# Keep the showcased projects at the top, then fill remaining slots with the most starred repos.
preferred=["page-replacement-simulator","pixorus-ecommerce-platform","ai-hallucination-checker","MineLab","MPLADS-AI-Forensic-Intelligence","DocuMind","ai-chatbot"]
by={x["name"].lower():x for x in r}; ordered=[by[k.lower()] for k in preferred if k.lower() in by]
ordered += [x for x in sorted(r,key=lambda z:(z.get("stargazers_count",0),z.get("pushed_at","")),reverse=True) if x not in ordered]
r=ordered
langs={}
for repo in r:
 if repo.get("size",0):
  for k,v in get(repo["languages_url"]).items(): langs[k]=langs.get(k,0)+v
ranked=sorted(langs.items(),key=lambda x:x[1],reverse=True); total=sum(langs.values()) or 1
# Pull the real profile contribution calendar: annual totals plus a 26-week grid.
contrib=0; days=[]; today=dt.datetime.now(dt.timezone.utc).date(); start=today-dt.timedelta(days=363)
q="query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){contributionsCollection(from:$from,to:$to){contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"
try:
 d=get("https://api.github.com/graphql",{"query":q,"variables":{"login":U,"from":start.isoformat()+"T00:00:00Z","to":today.isoformat()+"T23:59:59Z"}}); cal=d["data"]["user"]["contributionsCollection"]["contributionCalendar"]; contrib=cal["totalContributions"]; days=[x for w in cal["weeks"] for x in w["contributionDays"]]
except Exception as e: print("Contribution data unavailable:",e)
# Large Neofetch panel, with the GitHub avatar converted into green matrix ASCII.
b=txt(28,38,U+"@github:~$ neofetch",14,BLUE,"bold")
for i,line in enumerate(avatar_ascii(u.get("avatar_url", ""))): b+=f'<text x="28" y="{65+i*9}" font-family="monospace" font-size="8">{line}</text>'
b+=txt(405,102,U+"@github",18,BLUE,"bold")+txt(520,102,"──────────────────────────────────────────",13,MUTED)
account=dt.datetime.fromisoformat(u["created_at"].replace("Z","+00:00")); age=dt.datetime.now(dt.timezone.utc)-account
fields=[("Name",u.get("name") or U),("Role",u.get("bio") or "Computer Science student"),("Uptime",f"{age.days//365} years, {(age.days%365)//30} months on GitHub"),("Languages",", ".join(k for k,v in ranked[:4]) or "Not listed")]
for i,(k,v) in enumerate(fields):
 y=138+i*25; b+=txt(420,y,k+":",14,BLUE,"bold")+txt(548,y,"..........................",13,MUTED)+txt(575,y,v,14,FG)
b+=txt(420,249,"Contact",14,BLUE,"bold")+txt(548,249,"Email:",14,MUTED)+f'<a href="mailto:harshitbhardwaj205@gmail.com">{txt(610,249,"harshitbhardwaj205@gmail.com",14,FG)}</a>'
b+=txt(548,272,"GitHub:",14,MUTED)+f'<a href="https://github.com/{U}">{txt(610,272,"github.com/"+U,14,FG)}</a>'
b+=txt(420,306,"GitHub Stats",14,BLUE,"bold")+txt(548,306,"────────────────────────────────────────",13,MUTED)
active=sum(1 for x in days if x["contributionCount"]); current=best=run=0
for x in days:
 if x["contributionCount"]: run+=1; best=max(best,run)
 else: run=0
for x in reversed(days):
 if x["contributionCount"]: current+=1
 elif current: break
stars=sum(x.get("stargazers_count",0) for x in r)
b+=txt(420,333,f"Repos: ............ {len(r)}  |  Stars: ............ {stars}",14,FG)
b+=txt(420,357,f"Followers: ........ {u.get('followers',0)}  |  Following: ......... {u.get('following',0)}",14,FG)
b+=txt(420,381,f"Contributions: ..... {contrib}  |  Active days: ....... {active}",14,FG)
b+=txt(420,405,f"Streak: ............ {current}d  |  Best streak: ....... {best}d",14,FG)
b+=txt(28,447,U+"@github:~$",14,BLUE,"bold")
save("profile-card.svg",neon_panel(1000,470,b))
# Project directory panel in the same terminal/window treatment.
rows=txt(30,72,"$ ls ~/projects",15,FG,"bold")
for i,x in enumerate(r[:7]):
 y=116+i*45; desc=x.get("description") or ""; desc=desc[:70]+"..." if len(desc)>73 else desc
 rows+=txt(32,y,"drwx",13,GREEN)+f'<a href="{esc(x["html_url"])}">{txt(105,y,x["name"]+"/",16,BLUE,"bold")}</a>'+txt(430,y,desc,13,MUTED)+txt(960,y,"★ "+str(x.get("stargazers_count",0)),13,GREEN,"bold","end")
 if i<min(7,len(r))-1: rows+=f'<line x1="30" y1="{y+15}" x2="970" y2="{y+15}" stroke="#30363d"/>'
save("projects.svg",panel("ls ~/projects",1000,95+min(7,len(r))*45,rows))
# Language percentage bars, based on live repository language bytes.
pal=["#3572A5","#f34b7d","#e34c26","#f1e05a","#563d7c","#b07219"]; bars=txt(30,70,"$ cat languages.txt",15,FG,"bold")
for i,(k,v) in enumerate(ranked[:6]):
 y=111+i*39; p=100*v/total; bars+=txt(36,y,k,14,FG,"bold")+f'<rect x="250" y="{y-14}" width="590" height="13" rx="6" fill="#3b4149"/><rect x="250" y="{y-14}" width="{590*p/100:.1f}" height="13" rx="6" fill="{pal[i%len(pal)]}"/>'+txt(950,y,f"{p:.0f}%",13,MUTED,"normal","end")
save("languages.svg",panel("cat languages.txt",1000,85+max(1,min(6,len(ranked)))*39,bars))
# Contribution graph uses the final 26 weeks and live streak totals.
if days:
 grid=txt(30,70,"$ git log --since=26.weeks",15,FG,"bold"); recent=days[-182:]; mx=max([x["contributionCount"] for x in recent] or [1]); colors=["#161b22","#0e4429","#006d32","#26a641","#39d353"]
 for i,x in enumerate(recent):
  col,row=divmod(i,7); n=x["contributionCount"]; lvl=0 if n==0 else min(4,max(1,int(n/mx*4)+1)); grid+=f'<rect x="{30+col*15}" y="{91+row*15}" width="11" height="11" rx="3" fill="{colors[lvl]}"><title>{esc(x["date"])}: {n} contributions</title></rect>'
 grid+=txt(535,112,"STREAK",11,MUTED,"bold")+txt(535,140,f"{current} days",22,FG,"bold")+txt(535,174,"LONGEST",11,MUTED,"bold")+txt(535,202,f"{best} days",22,FG,"bold")+txt(535,236,"CONTRIBUTIONS THIS YEAR",11,MUTED,"bold")+txt(535,260,str(contrib),22,FG,"bold")
 save("contributions.svg",panel("git log --since=26.weeks",1000,290,grid))
else: save("contributions.svg",panel("git log --since=26.weeks",1000,130,txt(30,82,"Contribution data unavailable",14,MUTED)))
print(f"Updated {len(r)} repositories, {len(ranked)} languages and {contrib} yearly contributions.")
