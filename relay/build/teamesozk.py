def yapluz(s):
 assert s.endswith('\n')
 assert s.endswith(' \n') and '"' not in s and '\n' not in s[:-1]
 return 'dekhao("'+s[:-2]+'");\n' 
wrap={'yapluz':yapluz}
labels={'yapluz':['YAPL UrduZ','ZoraizQ/yapl-urduz']}
def register(reg):
 reg('yapluz','python',['-B','/tools/teamesozk/main.py'],[('dekhao(6 * 7);','42 \n'),('banao x = 3; dekhao(x + 4);','7 \n'),(yapluz('hello! \n'),'hello! \n')],'github.com/ZoraizQ/yapl-urduz/tree/f8b6dd94bc0d0763b521d26b9c785912ffb5a9f3')
