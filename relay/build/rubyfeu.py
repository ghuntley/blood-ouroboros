def feu(s):
 assert '__DATA__' not in s and all(t.strip()==t for t in s.split('\n'))
 return 's/^X//\n__DATA__\nX'+s+'\n'
wrap={'feu':feu}
labels={'feu':['FEU','Independent Ruby interpreter (subset)']}
def register(reg):
 reg('feu','ruby',['--disable-gems','/tools/rubyfeu/main.rb'],[('do 3\na/z\nend','zzz'),('s/b/B/g\n__DATA__\nabb','aBB'),(feu('hi🐍\n'),'hi🐍\n')],'github.com/TryItOnline/feu')
