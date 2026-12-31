# SPDX-License-Identifier: 0BSD
import arc53858a as old
D=old.D
start='+'*16+'>'+'+'*12+'>'+'+'*17+'<'
pairs={'"':'!>!<',"'":'!<!>', '!':'#!'}
def code(s):return s.translate(str.maketrans(pairs))
def dyn(d):return code(old.encode(d,'qw58'))
def emit(s):
 r=old.Program(start+D.join(code(v[1::2]) for v in s[:-1].split(D))+pairs['!'])
 r.original=s.original
 return r
def bridge(s):
 x=s.original
 alphabet='0123456789abcdefX'
 def key(c):
  n=ord(c)
  return c if c in alphabet else 'Z'+chr(71+n//16)+chr(71+n%16)
 text="'"+start+D.join(''.join(map(key,v)) for v in x.split(D))
 for c in sorted(set(x.replace(D,'')+alphabet)):
  text+=" '"+dyn(c)+' x sg |'+key(c)+'| drop'
 return text+" msg '#! msg\n"
wrap={'brainfeed55':emit}
labels={'brainfeed55':['!!brainfeed','18-cell interpreter with memory, numeric and character output / C WASI']}
negative='[open'
def register(reg):reg('brainfeed55','sun56055a',[],[('+++/>~.','3'),('+++?--,','Db'),('++!#?',' A'),('[test]+++.>#.','30')],'esolangs.org/wiki/!!brainfeed')
