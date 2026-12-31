def nogolfersland(s):
 assert s.isascii()
 r={'"':'84*2+','\\':'99*92++','\n':'52*','\r':'76+','\t':'9'}
 return ('"'+''.join(('"'+r[c]+'"') if c in r else c for c in s)+'"r{,}\n')
wrap={'nogolfersland':nogolfersland}
labels={'nogolfersland':['NoGolfersLand','Independent NoGolfersLand main-stack subset / QuickJS']}
def register(reg):
 reg('nogolfersland','qjs',['--std','--script','/tools/atlas10c.js'],[
 ('"!dlroW ,olleH"{,}','Hello, World!'),
 ('67*.','42'),
 ('4[D.1-]','4321'),
 ('7p6kPK*.','42'),
 ('0(2.)(3.)','2'),
 (nogolfersland('a"b\nc\\d\n'),'a"b\nc\\d\n')],'esolangs.org/w/index.php?title=NoGolfersLand&oldid=208562')
