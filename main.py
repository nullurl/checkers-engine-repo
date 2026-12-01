import json,os,sys,urllib.request as u
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("MAKEFUN_ENV_URL is not set")
F="abcdefgh"
D=((1,1),(1,-1),(-1,1),(-1,-1))
T={};N=[0];CAP=8000
def post(p,b):
 r=u.Request(U+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})
 try:
  with u.urlopen(r) as x:return json.load(x)
 except Exception as e:sys.exit(f"{p}: {e}")
def sq(f,r):return r*4+(f-(r&1))//2 if 0<=f<8 and 0<=r<8 else -1
def fr(i):return (i%4)*2+(i//4&1),i//4
def nm(i):
 f,r=fr(i);return F[f]+str(r+1)
def ms(m):return "".join(nm(i) for i in m)
def jp(b,i,p,s,path,out):
 f,r=fr(i);n=0
 for df,dr in (D if abs(p)==2 else ((1,s),(-1,s))):
  m=sq(f+df,r+dr);l=sq(f+2*df,r+2*dr)
  if m>=0 and l>=0 and b[m]*s<0 and not b[l]:
   v=b[m];b[m]=0;b[i]=0
   cr=abs(p)==1 and (r+2*dr==7 if s>0 else r+2*dr==0)
   b[l]=2*s if cr else p
   if cr:out.append(path+[l])
   else:jp(b,l,p,s,path+[l],out)
   b[l]=0;b[m]=v;b[i]=p;n=1
 if not n and len(path)>1:out.append(path)
def gen(b,s):
 c=[]
 for i,p in enumerate(b):
  if p*s>0:jp(b,i,p,s,[i],c)
 if c:return c
 q=[]
 for i,p in enumerate(b):
  if p*s<=0:continue
  f,r=fr(i)
  for df,dr in (D if abs(p)==2 else ((1,s),(-1,s))):
   l=sq(f+df,r+dr)
   if l>=0 and not b[l]:q.append([i,l])
 return q
def app(b,m,s):
 n=b[:];p=n[m[0]];n[m[0]]=0
 for a,z in zip(m,m[1:]):
  fa,ra=fr(a);fz,rz=fr(z)
  if abs(rz-ra)==2:n[sq((fa+fz)//2,(ra+rz)//2)]=0
 n[m[-1]]=2*s if abs(p)==1 and (fr(m[-1])[1]==7 if s>0 else fr(m[-1])[1]==0) else p
 return n
def ev(b,s):
 t=0
 for i,p in enumerate(b):
  if not p:continue
  f,r=fr(i);v=100 if abs(p)==1 else 170
  if abs(p)==1:v+=(r*8 if p>0 else (7-r)*8)+(2 if 2<=f<=5 else 0)
  else:v+=(2 if 2<=f<=5 else 0)
  t+=v if p>0 else -v
 return t*s
class A(Exception):pass
def qs(b,s,a,be,qd):
 st=ev(b,s)
 if st>=be:return be
 if st>a:a=st
 if qd<=0:return a
 for m in sorted(gen(b,s),key=len,reverse=True):
  if abs(fr(m[1])[1]-fr(m[0])[1])!=2:continue
  v=-qs(app(b,m,s),-s,-be,-a,qd-1)
  if v>a:a=v
  if a>=be:break
 return a
def sr(b,s,d,a,be):
 N[0]+=1
 if N[0]>CAP:raise A
 k=(bytes([x+2 for x in b]),s,d)
 if k in T:return T[k]
 mv=gen(b,s)
 if not mv:return -10000-d
 if d<=0:return qs(b,s,a,be,6)
 mv.sort(key=lambda m:-(len(m)*2+(fr(m[-1])[1]==(7 if s>0 else 0))+(fr(m[-1])[1]-fr(m[0])[1])*s))
 o=a;w=-10**9
 for m in mv:
  v=-sr(app(b,m,s),-s,d-1,-be,-a)
  if v>w:w=v
  if v>a:a=v
  if a>=be:break
 if w>o and w<be:T[k]=w
 return w
def best(b,s):
 mv=gen(b,s)
 if len(mv)==1:return mv[0]
 bm=mv[0]
 for d in (2,4,6,8):
  N[0]=0
  try:
   sc=sorted(((sr(app(b,m,s),-s,d-1,-10**9,10**9),m) for m in mv),key=lambda x:x[0])
   bm=sc[0][1]
  except A:break
 return bm
P={".":0,"b":1,"B":2,"w":-1,"W":-2}
while 1:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  q=g["position"].split();b=[P[c] for c in q[0]];s=1 if q[1]=="b" else -1
  mv=ms(best(b,s))
  if mv not in g["legal_moves"]:print("FALLBACK",g["position"],mv,g["legal_moves"],file=sys.stderr);mv=g["legal_moves"][0]
  g=post("/move",{"game":g["game"],"move":mv})
 print(f"game {g['game']} vs {g.get('opponent')} ({g.get('opponent_rating')}): {g['outcome']} by {g['reason']}",file=sys.stderr)
print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)
