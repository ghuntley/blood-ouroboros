import json
def lf(s):
 assert s.endswith('\n')
 return s[:-1]
def soros(s):
 return '^$ "'+''.join('\\n' if c=='\n' else ('\\'+c if c in '\\"$()[]|#;' else c) for c in s)+'"'
wrap={
 'zenlang':lambda s:'fn main() -> str { '+json.dumps(s).replace('{','{{').replace('}','}}')+' }',
 'fift':lambda s:'"'+s.replace('"','" type 34 emit "').replace(chr(10),'" type 10 emit "')+'" type','soros':soros,
}
rows=[
 ('sym','Sym','sym-lang','Q0tzly/sym',('6 7 * !','*'),('65 ! 66 !','AB')),
 ('soros','Soros','soros','casara/numbertext-rs',('^$ hi','hi'),('^$ $(a)\na beta','beta')),
 ('zenlang','ZenLang','zenlang','SonicZentropy/zenlang',('fn main() -> int { 6 * 7 }','42'),('fn main() -> str { "hi" }','hi')),
 ('fift','Fift','fift','broxus/fift',('6 7 * emit','*'),('"hi" type','hi')),
 ('oolang','OOLANG','OOLANG','RNM-Enterprises/oolang',('O'+'Ǿ'*64+'ₒ','A'),('O'+'Ǿ'*64+'O⭕ₒ','B')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,_,url,a,b in rows:reg(n,'teamrustk',[n],[a,b],'github.com/'+url)
