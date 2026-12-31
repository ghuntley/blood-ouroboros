import re,json
def wenpy12(s):
 assert s.endswith('\n') and '、' not in s
 return '曰多詞之合：'+s[:-1].replace('\n','、換之、')
def alaguf12(s):
 assert '"' not in s and '\n' not in s
 return '>"'+s+'"$! $#<\n^0<'
def illgol12(s):
 x=[]
 for p in re.findall(r'[^"\n]+|["\n]',s):
  x.append('out tty '+str(ord(p)) if p in ('"','\n') else 'print "'+p+'"')
 return ';'.join(x)+' FIN'
def divgs12(s):return 'PROGRAM Relay; BEGIN WRITE_TEXT(0,0,0,0,'+json.dumps(s)+'); FRAME; END'
def xanadu12(s):return 'int main () { print_string('+json.dumps(s)+'); return 0; }'
def dit12(s):
 assert s.isascii() and '\n' not in s
 x=['x T ascii','x res 1 1 1','x init','p1']
 for p in re.findall(r'[^ "$\\]+| +|["$\\]',s):
  if p in ('"','$','\\'):x.extend(['N'+str(ord(p)),'h1'])
  elif p[0]==' ':x.append('h'+str(len(p)))
  else:x.append('t'+p)
 return '\n'.join(x[:4])+'\n'+' '.join(x[4:])+'\nx trailer\nx stop\n'
def es(n):return 'esolangs.org/w/index.php?oldid='+str(n)
spec={
'wenpy12':('文言Python','Classical Chinese expressions and word composition',es(175266),[
('曰一數一式七增二','9\n'),
('吾有一詞名x為sun\n曰三詞之合：x、空之、day','sun day\n'),
('吾有一陣以i為元圍從三到一每次去一\n 曰一數一式i增一','4\n3\n2\n')]),
'alaguf12':('ALAGUF','Directional stack machine and display',es(21504),[
('>\'46\'\'4\'*$! $#<\n^0<','42'),
('>\'64\'+1$! $#<\n^0<','A'),
('>"hi"4$! $#<\n^0<','1')]),
'illgol12':('ILLGOL','Word variables and terminal operations','github.com/catseye/Illgol-Grand-Mal/blob/a6b66db4b55117be5bfef317c1e65b1011cea1a3/1.%20ILLGOL/doc/illgol.txt',[
('*a=6; print str (a * 7) FIN','42'),
('for a=65 to 67 {out tty a;} FIN','ABC'),
('out tty 65535 + 66; print "ok" FIN','Aok')]),
'divgs12':('DIV Games Studio','Process expressions and frame text events','rosettacode.org/w/index.php?title=Hello_world/Text&oldid=423581#DIV_Games_Studio',[
('PROGRAM A; BEGIN x=6; WRITE_TEXT(0,1,1,0,"ok"); FRAME; END','ok'),
('PROGRAM B; BEGIN x=6*7; WRITE_INT(0,0,0,0,&x); FRAME; END','42'),
('PROGRAM C; BEGIN x=7; x=x+3; WRITE_INT(0,1,1,0,&x); WRITE_TEXT(0,3,1,0,"!"); FRAME; END','10!')]),
'xanadu12':('Xanadu','Imperative function bodies and loops','rosettacode.org/w/index.php?title=N-queens_problem&oldid=421187#Xanadu',[
('int main () {var: int a;; a=3; while(a>0){print_string("x");a=a-1;}return 0;}','xxx'),
('int main () {var: int n;; n=7*6; if(n==42){print_string("yes");}return 0;}','yes'),
('int main () {print_string("ok");print_newline();return 0;}','ok\n')]),
'dit12':('DITROFF','Device-independent typesetter motion and glyph commands','man7.org/linux/man-pages/man5/groff_out.5.html',[
('p1\ntAB\nh2\ntC\nx stop','AB  C'),
('p1\nH3\nh-1\nN65\nx stop','  A'),
('p1\ntxy\nH1\ncB\nv1\nH0\ntC\nx stop','xB\nC')])}
labels={k:[n,d+' / CPython WASI'] for k,(n,d,r,t) in spec.items()}
wrap={k:globals()[k] for k in labels}
def register(reg):
 for k,(_,_,ref,tests) in spec.items():reg(k,'python',['-B','/tools/ivy50612a/main.py',k],tests,ref)
