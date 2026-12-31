# SPDX-License-Identifier: 0BSD
import ivy50620a as old
D=old.D
alphabet='&<>^v+-0123456789xy'
pos={c:(i+1)//2*(-1 if i%2 else 1) for i,c in enumerate(alphabet)}
def move(x):return 'c'*x if x>=0 else 'd'*((-x+1)//2)+'c'*(x%2)
init=''
for c,x in pos.items():init+=move(x)+'a'*((ord(c)+1)//2)+'b'*(ord(c)%2)+move(-x)
def output(s):
 acc=[];loc=0
 for c in s:
  acc.append(move(pos[c]-loc)+'e');loc=pos[c]
 return ''.join(acc)+move(-loc)
def dynamic(d):return d.translate(str.maketrans({c:output(t) for c,t in old.commands.items()}))
class Text(str):pass
def emit(s):
 t=Text(init+D.join(''.join(map(output,x)) for x in s.split(D)))
 t.raw=s
 return t
def bridge(t):
 keys='KLMNOPQRSTUVWYEFGHI'
 table={c:output(t) for c,t in old.commands.items()}
 table.update({c:c for c in 'abcde' if c not in table})
 # Alphabet must include generated command characters, which are themselves terminals after the first parallel rewrite.
 table.update(zip(keys,map(lambda c:output(c),alphabet)))
 table['J']=init
 return ''.join(c+'::['+v+']' for c,v in table.items())+'Z::[]Q[Z$]' .replace('Q','~')+'J'+D.join(x.translate(str.maketrans(alphabet,keys)) for x in t.raw.split(D))+'Z~'
wrap={'tttt55':emit}
labels={'tttt55':['Tttt','Two-way integer tape with paired loops and asymmetric strides / C WASI']}
negative='ai'
def register(reg):reg('tttt55','spr52055a',[],[('aibfj','10'),('akignorelfcg','2\n'),('accadf','2'),('a'*33+'be','A')],'esolangs.org/wiki/Tttt')
