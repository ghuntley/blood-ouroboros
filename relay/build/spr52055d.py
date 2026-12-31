# SPDX-License-Identifier: 0BSD
import ivy50648a as old,json
D=old.D
def code(s):return s.translate({n:'-'+str(n)+'\n-1*\n&' for n in range(128)})
def dynamic(d):return code(old.table(d,'smellivy'))
class Text(str):pass
def emit(s):
 p=Text(D.join(map(code,s.split(D)))+'\n')
 p.raw=s
 return p
def bridge(s):
 src=old.emit(s.raw)
 lines=src.splitlines()
 for i,line in enumerate(lines):
  if i<19 or not line.startswith('    x = x.replace('):continue
  a,b=line.rsplit(', ',1)
  lines[i]=a+', '+json.dumps(code(json.loads(b[:-1])))+')'
 lines[-1]='    print(x + '+json.dumps(code('\n'))+')'
 return '\n'.join(lines)+'\n'
wrap={'sey55':emit}
labels={'sey55':['Sey','Adjacent-line stack arithmetic and ASCII output / C WASI']}
negative='&.'
def register(reg):reg('sey55','spr52055d',[],[('-9\n-8*\n&.','H'),('-65\n-1*^\n&&.','AA'),('-10\n-7*\n&-33\n-1*\n&.','F!')],'esolangs.org/wiki/Sey')
