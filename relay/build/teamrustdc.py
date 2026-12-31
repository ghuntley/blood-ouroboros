def raku(s):
 return "print '"+s.replace('\\','\\\\').replace("'","\\'")+"';\n"
wrap={'raku':raku}
labels={'raku':['Raku','mutsu']}
def register(reg):
 reg('raku','teamrustdc',[],[('say 6*7;','42\n'),("print 'Hi';","Hi"),("print 'a\\\\b';","a\\b")],'github.com/tokuhirom/mutsu')
