from json import dumps
def q(s):return dumps(s,ensure_ascii=False)
def candela(expr):return 'fn relay(){return '+expr+';} fn main(){}'
wrap={'archscript':q,'aura':lambda s:'relay: '+q(s),'candela':lambda s:candela(q(s))}
rows=[
 ('archscript','ArchScript','archscript','Cleta-LLC/archscript','6 * 7','"x" + "y"'),
 ('aura','Aura','aura-lang','aura-config/aura-lang','relay: 6 * 7','relay: "x" + "y"'),
 ('candela','Candela','candela-lang','lumen-fx/candela',candela('6 * 7'),candela('"x" + "y"'))]
labels={n:[name,engine] for n,name,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b in rows:reg(n,'teamrustbg',[n],[(a,'42'),(b,'xy')],'github.com/'+url)
