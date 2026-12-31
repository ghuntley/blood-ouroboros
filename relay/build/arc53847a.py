import re,json
import spr52047a
def trace(s):return '---: '+s+'\n001: done\n'
def bulgu(s):return trace(spr52047a.bulgu(s))
def dont(s):
 assert s.startswith('---: ') and s.endswith('\n001: done\n')
 payload=s.splitlines()[0][5:]
 assert len(payload.split())==1 and trace(payload)==s
 return 'give done unless done ; have '+payload+' ;'
def serial(body):
 return 'DEF MAIN()\nDECL INT H\nDECL STATE_T ST\nDECL MODUS_T MODE\nMODE=#SYNC\nCOPEN(:SER_2,H)\n'+body+'\nCCLOSE(H,ST)\nEND\n'
def kuka(s):return serial('CWRITE(H,ST,MODE,"%s",'+json.dumps(s)+')')
def vd(s):return 'VirtualDub.Log('+json.dumps(s).replace('}',r'\x7d').replace('@',r'\x40').replace('~',r'\x7e')+');'
def chain(body,gate='.'):
 return '=1T/.2+4+/.3+/'+gate+'5+/.::`7. | T -> '+body+'\n'
def wz(s):
 assert not any(c in s for c in ('}','@','~','\n',' | ',' -> '))
 return chain('signal:='+s+'~}')
def replay(s):
 assert s.endswith('\n') and s.count(' -> ')==1 and s.count('\n')==1
 return s.replace(' -> ','\n')
wrap={fn.__name__+'arc47':fn for fn in (replay,wz,vd,kuka,dont)}
drivers={'bulguspr47':bulgu}
def table(d,n):return d.encode().hex()
def number(s):return 'CWRITE(H,ST,MODE,"%d",'+s+')'
def es(id):return 'esolangs.org/w/index.php?oldid='+str(id)
items=[
 ('Replay',es(143809),'state graph, transition trace and cyclic dispatch',[('A\nB\nC','A -> B\nB -> C\n'),('11\n22\n33\nend','11 -> 22\n22 -> 33\n33 -> end\n'),('stop','')],'x\ny\nx\nz'),
 ("Wittgen's Zucchini",es(43633),'threshold network and queued Wittgen signals',[(wz('Hi'),'Hi'),(chain('v:=ab}signal:=@v}@v}~}'),'abab'),(chain('signal:=AxB~}','. . '),'x')],'=1T/.2+ | T -> a:=bad}'),
 ('vdscript','github.com/shekh/VirtualDub2/blob/942a73abf23a721e5bb9f319960b8374429909f9/src/VirtualDub/source/Script.cpp','Sylia assignment, arithmetic and log messages',[('declare x=6;VirtualDub.Log("value "+x*7);','value 42'),('declare y=8;y=y+1;VirtualDub.Log("v"+y);','v9'),(r'VirtualDub.Log("\x41"+"B");','AB')],'VirtualDub.Log(missing);'),
 ('KUKA Robot Language','github.com/antlr/grammars-v4/blob/a58b487713d0cbe314ac14bc113aa664c7379083/kuka/krl.g4','typed variables and serial channel simulation',[(serial(number('6*7')),'42'),(serial('DECL INT A\nA=15-7\n'+number('A*2')),'16'),(kuka('ok'),'ok')],serial(number('"oops"'))),
 ('DOESNT',es(172255),'ring rewriting, greedy prefix matching and bail',[('give taken unless a , b , taken ; have a b c d e ;','---: a b c d e\n001: a b taken\n'),('give x unless a b !! , x , y ; give y unless a b c , x , y ; have a b c d ;','---: a b c d\n002: y c d\n001: y x\n'),('give stop unless stop ; have red blue ;','---: red blue\n001: stop\n')],'give x unless x ;')]
labels={k:[x[0],x[0]+' '+x[2]+' subset / CPython WASI'] for k,x in zip(wrap,items)}
def register(reg):
 for k,(_,url,_,tests,_) in zip(wrap,items):reg(k,'python',['-B','/tools/arc53847a/'+k[:-5]+'.py'],tests,url)
