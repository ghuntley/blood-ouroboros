import json,base64
D='__INSERT_TABLE__'
def hexwords(s):return s.encode('ascii').hex(' ').upper()+' ' if s else ''
def marble(s):return D.join(map(hexwords,s.split(D)))
def vcl(body):
 return 'vcl 4.1; backend default none; sub vcl_recv { return(synth(200)); } sub vcl_synth { synthetic('+body+'); return(deliver); }'
def varnish(s):
 l,r=s.rstrip('\n').split(D)
 d='"'+D+'"'
 for a,b in zip('0123456789abcdefX','ghijklmnopqrstuvw'):d='regsuball('+d+',"'+a+'","'+b+'")'
 for a,b in zip('0123456789abcdefX','ghijklmnopqrstuvw'):d='regsuball('+d+',"'+b+'","'+hexwords(a)+'")'
 return vcl('"'+l+'" + '+d+' + "'+r+'"')
def check(s):
 assert "'" not in s and '\n' not in s
 return "Return '"+s+"'"
def soql(s):return "SELECT '"+s.replace("'","''")+"' LIMIT 1"
def psi(body):return '$import?io\nusing namespace std;\nfunction main(int argC, string argV) @ signed { '+body+' return 0; }\n'
def psiwrap(s):return psi('print('+json.dumps(s)+', end <- "");')
def kitanai(s):
 return ('print "'+D+'" ').join('print(bsfd"'+base64.b64encode(t.encode()).decode()+'") ' for t in s.split(D)).rstrip()+'\n'
wrap={'kitanai':kitanai,'psi26':psiwrap,'soql26':soql,'rncheck':check,'vcl26':varnish,'marbelous':marble}
labels={'kitanai':['Kitanai','Kitanai prefix functions, conversions and memory subset'],'psi26':['Ψ++','Psi++ signed main, local bindings and named print arguments subset'],'soql26':['Socrata Query Language','SoQL scalar SELECT and predicate subset, singleton row'],'rncheck':["Remove n' Check",'Matching-machine string rewriting with empty auxiliary input'],'vcl26':['VCL','Varnish synthetic response and regsuball subset'],'marbelous':['Marbelous','Two-dimensional vertical arithmetic board subset']}
refs=dict(kitanai='Kitanai&oldid=172905',psi26='%CE%A8%2B%2B&oldid=183780',soql26='dev.socrata.com/docs/functions/',rncheck='Remove_n%27_Check&oldid=174031',vcl26='github.com/varnishcache/varnish-cache/blob/master/doc/sphinx/reference/vcl.rst',marbelous='Marbelous&oldid=74776')
tests={
 'marbelous':[('40 45\n++ -3','AB'),('82 21\n>> <<\n++ +1','BC'),('41 42\n.. ..','AB')],
 'rncheck':[("Check '': 3\nReturn 'bad'\nReturn 'good'",'good'),("Remove 'ab': 3\nReturn 'oops'\nReturn 'empty'",'empty'),("Check 'x': 3\nReturn 'no'\nReturn 'yes'",'no')],
 'kitanai':[('println(string(mul 6 7))','42\n'),('print(add "cat" "fish")','catfish'),('print(bsfd"UXVpbg==")','Quin'),('$"x"[sub 90 20]print(string($"x"@))','70')],
 'psi26':[(psi('int i <- 7; print(i * 6);'),'42\n'),(psi('string x <- "bytes"; print(x, "ok", sep <- "/");'),'bytes/ok\n'),(psi('print(4 + 8, end <- "!");'),'12!')],
 'vcl26':[(vcl('regsuball("abab","a","x")'),'xbxb'),(vcl('regsub("abcabc","bc","d") + "!"'),'adabc!'),(vcl('regsuball("hi","h","")'),'i')],
 'soql26':[("SELECT upper('Hi') LIMIT 1",'HI'),("select lower('ABC') where starts_with('road','ro')",'abc'),("select upper('abc') where starts_with('tree','x')",'')]}
bad={'marbelous':'AF 4P','rncheck':"Remove 'x' to 2",'psi26':psi('print(unbound);'),'kitanai':'print(bogus 1)','soql26':"select notfound('a')",'vcl26':vcl('missing("a")')}
def register(reg):
 for k,ref in refs.items():
  reg(k,'python',['-B','/tools/spire48626a.py',k],tests[k],('esolangs.org/w/index.php?title=' if 'oldid' in ref else '')+ref)
