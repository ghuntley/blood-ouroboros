import json
def cbang(s):
 return 'O::'+json.dumps(s,ensure_ascii=False)+';'
def firstreplace(s):
 assert s and '\n' not in s and '\r' not in s
 return 'Q'+s[1:]+'\nQ\n'+s[0]+'\n'
def gsc(s):
 assert s.endswith('\n')
 return 'main() { iprintln('+json.dumps(s[:-1],ensure_ascii=False)+'); }\n'
def meowtom(s):
 assert s.endswith('\n')
 return 'meow('+json.dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'meowtom':meowtom,'gsc':gsc,'firstreplace':firstreplace,'cbang':cbang}
labels={'meowtom':['Meow (tommyaweosme)','Meow control and scalar subset / CPython WASI'],'gsc':['GSC','Game Script main and console subset / CPython WASI'],'firstreplace':['Firstreplace','Firstreplace rules / CPython WASI'],'cbang':['C!','C! typed scalar commands / CPython WASI']}
tests={
 'firstreplace':[('ababab\nab\ncd\n','cdabab'),('test\nes\neses\nse\nxx\n','texxst'),('book\nz\na','book')],
 'cbang':[('I:x,4;I:y,x+3;Q[y>5,O::"winner";];O::S<y;','winner7'),('S:a,"ababa";M[a,"b","c"];J[a,"!"];O::a;','acaca!'),(cbang('a"\\\nb'),'a"\\\nb')],
 'gsc':[('main(){ x = 6; y = x * 7; if (y > 35) { iprintln("score " + y); } }','score 42\n'),('main(){n=2; while(n>0){iprintln(n); n--;}}','2\n1\n'),(gsc('a"\\b\n'),'a"\\b\n')],
 'meowtom':[('x = meow(4)\nmew(x > 1):\n    meow(x)\n    x = meow(x-1)','4\n3\n2\n'),('n = meow(feed("7"))\nroar(n == 7):\n    meow(kitty(n*6)+"!")\npurr,:\n    meow("no")','42!\n'),(meowtom('a"\\b\n'),'a"\\b\n')]}
def register(reg):
 for n,ref in [('cbang','esolangs.org/w/index.php?title=C!&oldid=197732'),('firstreplace','esolangs.org/w/index.php?title=Firstreplace&oldid=82982'),('meowtom','esolangs.org/w/index.php?title=Meow_(tommyaweosme)&oldid=160564'),('gsc','plutonium.pw/docs/modding/gsc/how-to-gsc/')]:
  reg(n,'python',['-B','/tools/pulse25a/'+n+'.py'],tests[n],ref)
