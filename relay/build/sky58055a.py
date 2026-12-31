# SPDX-License-Identifier: 0BSD
import collections,sky58055c
D='__INSERT_TABLE__'
abc='0123456789abcdefX'
def binary(n):return format(n,'b')
def sym(n):return '.'+(binary(n) if n else '')+'.'
def call(c):return chr(97+abc.index(c))+'[0];'
def dyn(s):return s.translate({ord(c):sky58055c.fragment(i)+'\n' for i,c in enumerate(abc)})
def emit(s):
 assert s.isascii() and s.endswith('\n')
 left,right=s[:-1].split(D)
 assert left.endswith(';') and right
 trans=collections.defaultdict(dict)
 for i,c in enumerate(abc):
  v=';'+call(c)
  for j,(a,b) in enumerate(zip(v,v[1:])):trans[a][b]=0 if j else i
 def token(a,b):
  return sym(trans[a].setdefault(b,len(trans[a])))
 def section(t):return ''.join(token(a,b) for a,b in zip(t,t[1:]))
 run=section(left)+D+section(';'+right)
 hd=''
 for source in dict.fromkeys(left+''.join(call(c) for c in abc)+right):
  hd+=('.' if source==right[-1] else '')+'.'+binary(ord(source))+'.'
  for c,x in trans[source].items():
   hd+='-'+binary(x)+'---'+binary(ord(c))+'-'
 return D.join(map(sky58055c.tagged,(hd+'!..'+run).split(D)))
wrap={'pdaer55':emit}
labels={'pdaer55':['PDA-er','Deterministic pushdown transitions, explicit inputs and accepting traces / C WASI']}
negative='.1000001.-1---101!'
def register(reg):
 reg('pdaer55','sky58055a',[],[
 ('..1000001.!..','A\n'),
 ('.1000001.-1---1000010-..1000010.!...1.','AB\n'),
 ('.1000011.-0--11-1000100-.1000100.-1-11--1000101-..1000101.!.....1.','CDE\n'),
 ('.1000010.----1000100-..1000100.!..','BD\n'),
 ('.1000010.-1---1000011-..1000011.!....','')],'esolangs.org/wiki/PDA-er')
