import json
q=json.dumps
wrap={
 'nickel':lambda s:'let x = '+q(s)+' in x',
 'numbat':lambda s:'let x = '+q(s).replace('{','{{').replace('}','}}')+'\nx',
}
rows=[
 ('nickel','Nickel','nickel-lang-core','nickel-lang.org/',('"a" ++ "b"','ab'),('let f = fun x => x in f "yes"','yes')),
 ('numbat','Numbat','numbat','numbat.dev/',('6 * 7','42'),('let x = "hello"\n"{x}!"','hello!')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,_,url,a,b in rows:reg(n,'teamrustb',[n],[a,b],url)
