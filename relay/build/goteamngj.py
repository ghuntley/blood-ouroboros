from goteaml import line
def rumo(s):
 t=line(s)
 assert '~R34!' not in t and '~R96!' not in t and '\r' not in t
 v='`'+t.replace('"','~R34!').replace('`','~R96!')+'`'
 for k in (34,96):
  v='import(`text`).replace('+v+',`~R'+str(k)+'!`,string(char('+str(k)+')),-1)'
 return 'import(`fmt`).println('+v+')\n'
wrap={'rumo':rumo}
labels={'rumo':['rumo','malivvan/rumo']}
def register(reg):
 reg('rumo','goteamngjrumo',[],[('x := 7; import(`fmt`).println(6*x)\n','42\n'),(rumo('a"`b\n'),'a"`b\n')],'github.com/malivvan/rumo')
