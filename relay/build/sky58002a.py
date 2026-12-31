from collections import Counter
import json,string
D='__INSERT_TABLE__'
abc='0123456789abcdefX'
class Program(str):pass
def unit(s,codes,prefix,suffix):
 x=Program(prefix+D.join(t.translate({ord(c):v for c,v in codes.items()}) for t in s.split(D))+suffix)
 x.source=s;x.codes=codes;x.start=prefix;x.end=suffix
 return x
def ordered(s):
 return abc+''.join(c for c,_ in Counter(s.replace(D,'')).most_common() if c not in abc)
start=""".version 7.0
.target sm_52
.address_size 64
.extern .func (.param .s32 status) vprintf (.param .b64 format, .param .b64 valist);
.global .align 1 .b8 message[] = {
"""
end="""0};
.visible .entry relay() {
.reg .b64 %rd<4>;
.param .b64 param0;
.param .b64 param1;
mov.u64 %rd1, message;
cvta.global.u64 %rd2, %rd1;
st.param.b64 [param0], %rd2;
mov.u64 %rd3, 0;
st.param.b64 [param1], %rd3;
call.uni (_), vprintf, (param0, param1);
ret;
}
"""
def ptx(s):
 assert '\0' not in s
 return unit(s,{c:''.join(str(x)+',' for x in c.encode())*(2 if c=='%' else 1)+'\n' for c in ordered(s)},start,end)
def mynah(t):
 q=lambda s:json.dumps(s,ensure_ascii=False).replace('$','\\$')
 return ('let m = {'+','.join(q(k)+':'+q(v[:-1]) for k,v in t.codes.items())+'}\nprint('+q(t.start[:-1])+')\nlet buf=""\nlet z=0\nfor c in '+q(t.source)+' {\n if z>0 { buf+="\\n" }\n buf+=m[c]\n z+=1\n if z==64 { print(buf)\n buf=""\n z=0 }\n}\nif z>0 { print(buf) }\n'+('print('+q(t.end[:-1])+')\n' if t.end else ''))
def cube(s):
 codes={};pre='x\n'
 for i,c in enumerate(ordered(s),1):
  n=ord(c)*57%256 or 256
  assert ord(c)<128
  pre+="x'"+'\n'*n+'x\n'
  codes[c]='x2'+'\n'*(i-1)+' .9\nx2'+'\n'*i
 return unit(s,codes,pre+'x2'+'\n'*(len(codes)+1),'')
def lira(t):
 assert ']====]' not in t.source and '~Q7!' not in t.source
 q=lambda x:chr(39)+json.dumps(x)[1:-1].replace(chr(39),chr(92)+chr(39))+chr(39)
 return ('local raw = [====[\n'+t.source.replace('"','~Q7!')+']====]\nlocal text = string.replace(raw, \'~Q7!\', \'\\x22\')\nlocal m = {'+','.join('['+str(ord(c))+']='+q(v[:-1]) for c,v in t.codes.items())+'}\nprint('+q(t.start[:-1])+')\nlocal chunk={}\nfor i=1,#text do\nchunk[#chunk+1]=m[text:byte(i)]\nif #chunk==4096 then print(table.concat(chunk,\'\\n\')) chunk={} end\nend\nif #chunk>0 then print(table.concat(chunk,\'\\n\')) end\nprint('+q(t.end[:-1])+')\n')
wrap={'ptx02':ptx,'cube58002':cube}
hosts={'mynah':mynah,'lira':lira}
def table(d,n):return d.translate({ord(c):v for c,v in wrap[n]('').codes.items()})
labels={'ptx02':['PTX','Numeric global initializers, register arithmetic and vprintf / C WASI'],'cube58002':['Cubestate','Cube rotations, top-face sampling and tape / C WASI']}
refs={'ptx02':'docs.nvidia.com/cuda/archive/11.8.0/ptx-writers-guide-to-interoperability/index.html','cube58002':'esolangs.org/w/index.php?title=Cubestate&oldid=92899'}
def offset(op):return ptx('12345').replace('cvta.global',op+'\ncvta.global')
bad={'ptx02':[offset('add.u64 %rd1,%rd1,9;'),ptx('hi').replace('message;','%rd9;')],'cube58002':['x3\n','x .12\n']}
def cases():
 return {'ptx02':[(offset('add.u64 %rd1,%rd1,2;'),'345'),(offset('mul.lo.u64 %rd0,2,2; add.u64 %rd1,%rd1,%rd0;'),'5'),(offset('sub.u64 %rd1,%rd1,0;'),'12345'),(ptx('50% off!\n'),'50% off!\n')],'cube58002':[('\n .1','\n'),('\n'*7+' .2','A'),('x\nx\x27\n .3','\x0c'),(cube('Hello, Cube!\n'),'Hello, Cube!\n')]}
def register(reg):
 for n,x in cases().items():reg(n,'sky58002a',[n],x,refs[n])
