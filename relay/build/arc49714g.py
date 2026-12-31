import json,arc49717f as rw,arc49761a as a,spire48662a as w
D=w.D
def code(c):
 n=ord(a.mapping(c))-71
 return f'+{n}/-{n}/'
def dyn(d,k):
 if k in ('overload61','dots61','cosmic61','filecode61','sdapl'):return a.mapping(d).replace('','G')[1::1] if d else ''
 if k=='tham':return a.dyn(d,k)
 v=d.translate({ord(c):code(c) for c in w.ABC})
 return v if k in ('gurling17','rewind17') else v.encode().hex()
def rewind(s):
 l,r=s.split(D)
 return rw.fixed(l,0,71)+D+rw.fixed(r,71,None)+'\n'
def overload(s):return "'G[]"+a.overload61(s)
def converge(s):
 l,r=s.removesuffix('\n').split(D)
 return 'import Sys\nfunc main():\n    m := Dict'+json.dumps({c:dyn(c,'aris14') for c in w.ABC})+'\n    out := '+json.dumps(l)+'\n    for c := "'+D+'".iter():\n        out += m[c]\n    Sys::println(out + '+json.dumps(r)+')\n'
wrap={'converge':converge,'rewind17':rewind,'overload61':overload}
labels={}
def register(reg):pass
