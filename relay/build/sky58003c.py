import json
D='__INSERT_TABLE__'
labels={'xvector03':['XVector','Integer 3D cross-product guards and character output / C WASI']}
def table(d,k):return d
class Code(str):
 def replace(self,d,sub,*args):
  if d!=D:return super().replace(d,sub,*args)
  s=self.raw.replace(d,sub)
  import io
  buf=io.StringIO();buf.write('1 0 0 0 0 0 0 1 0\n')
  for i,c in enumerate(s):buf.write(f'1 0 0 0 {i} -1 0 0 1 0 0 {ord(c)}\n')
  return buf.getvalue()
def encode(s):
 assert s.isascii()
 v=Code(D);v.raw=s;return v
wrap={'xvector03':encode}
def host(s):
 stride=16
 body=',"\\n",'.join('"1 0 0 0 ",i+'+str(i)+'," -1 0 0 1 0 0 ",String.codePointAt(s,i+'+str(i)+')' for i in range(stride))
 return '@f(s){i=0;n=sizeOf(s);print("1 0 0 0 0 0 0 1 0");while(i+16<=n){print('+body+');i=i+16;};while(i<n){print("1 0 0 0 ",i," -1 0 0 1 0 0 ",String.codePointAt(s,i));i=i+1;};};f('+json.dumps(s.raw)+');\n'
hosts={'hxs':host}
def register(reg):
 reg('xvector03','sky58003c',[],[('1 0 0 0 0 0 0 1 0\n1 0 0 0 0 -1 0 0 1 0 0 65','A'),('0 0 1 0 0 0 0 22 0\n0 0 1 22 0 0 0 -1 0 0 0 3','B'),('1 0 0 0 0 0 0 2 0\n1 0 0 0 1 -2 0 0 1 0 1 34\n1 0 0 0 0 -2 0 0 1 0 0 34','DC')],'esolangs.org/w/index.php?title=XVector&oldid=159615')
