from json import dumps as q
def monkey(s):
 assert '"' not in s
 return 'let s = "'+s+'"; s;'
def pascal(s):
 assert s.endswith('\n') and "'" not in s and '\n' not in s[:-1]
 return "program Relay;begin writeln('"+s[:-1]+"');end.\n"
_UIUA_CHUNK=32768
_UIUA_SEP='"\njoin : "'
def uiua_lines(s):
 # Only the single ASCII table literal can exceed one chunk. The static
 # parts were split by compactuiua before quoting, so no escape is cut.
 import re
 return re.sub(r'(?m)(?<=^join : ")[0-9a-fX]+(?="$)',
               lambda m:_UIUA_SEP.join(m[0][i:i+_UIUA_CHUNK] for i in range(0,len(m[0]),_UIUA_CHUNK)),s)
def rune_with_lines(s):
 marker='__INSERT_TABLE__'
 if marker not in s:return 'pub fn main(){'+q(uiua_lines(s))+'}'
 a,b=s.split(marker)
 assert a.endswith('\njoin : "') and b.startswith('"\n')
 return ('pub fn main(){let s='+q(marker)+';let o='+q(a)+';let n=0u64;'
         'while n<s.len(){if n>0u64{o.push_str('+q(_UIUA_SEP)+');}'
         'let e=std::cmp::min(n+'+str(_UIUA_CHUNK)+'u64,s.len());o.push_str(s[n..e]);n=e;}'
         'o.push_str('+q(b)+');o}')
wrap={
 'monkey': monkey,
 'rune':rune_with_lines,
 'rego':lambda s:'concat("",[`'+s+'`])',
 'hcl':lambda s:'true ? '+q(s)+' : ""',
 'dhall':lambda s:'let x = '+q(s).replace('${',chr(92)+'${')+' in x\n',
 'uiua':lambda s:'""\njoin : '+q(s),
 'evalexpr':lambda s:q(s)+' + ""',
 'pascal':pascal,
}
def pancakes(n):
 return 'Put this '+'x'*n+' pancake on top!\n'
rows=[
 ('monkey','Monkey','monkey-evaluator','monkeylang.org/',('let a=5; a*3;','15'),('let x=fn(a){a*2};x(4);','8')),
 ('uiua','Uiua','Uiua','www.uiua.org/',('reverse "abc"','cba'),('drop 1 "abcd"','bcd')),
 ('rune','Rune','Rune','rune-rs.github.io/',('pub fn main(){if 6*7==42 {"yes"} else {"no"}}','yes'),('pub fn main(){let x="a";x+"b"}','ab')),
 ('rego','Rego','Regorus','www.openpolicyagent.org/docs/policy-language',('6*7','42'),('concat("",["HEL","LO"])','HELLO')),
 ('dhall','Dhall','serde_dhall','dhall-lang.org/',('"Hi" ++ "!"','Hi!'),('if True then "yes" else "no"','yes')),
 ('hcl','HCL','hcl-rs','github.com/hashicorp/hcl',('2+4','6'),('true ? "y" : "n"','y')),
 ('evalexpr','Evalexpr','evalexpr','github.com/ISibboI/evalexpr',('2*5','10'),('"a"+"b"','ab')),
 ('windy','Windy','windy-lang','github.com/sisobus/windy-lang',('67*.@','42 '),('≫x"xAx"x,x@','A')),
 ('pancake','Pancake Stack','pancakestack','esolangs.org/wiki/Pancake_Stack',(pancakes(65)+'Show me a pancake!\nEat all of the pancakes!\n','A'),(pancakes(32)+pancakes(34)+'Put the top pancakes together!\nShow me a pancake!\nEat all of the pancakes!\n','B')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
labels['pascal']=['Pascal','pascal-rs interpreter']
def register(reg):
 for n,_,_,url,a,b in rows:reg(n,'fastmonkey' if n=='monkey' else 'regolarge' if n=='rego' else 'extra',[n],[a,b],url)
 reg('pascal','pascal',[],[('program Test;begin writeln(6*7);end.','42\n'),('program Ho;var i:integer;begin for i:=1 to 3 do writeln(i);end.','1\n2\n3\n')],'github.com/yingkitw/pascal-rs')
