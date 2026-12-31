def rusp(s):
 assert not s.endswith('\\') and '"' not in s.replace('\\"','')
 return '(print "'+s+'")\n'
wrap={'rusp':rusp}
labels={'rusp':['Rusp','roscale/rusp']}
def register(reg):
 reg('rusp','teamrustrusp',[],[('fn add (x y) (+ x y) (println (add 32 10))','42\n'),('let x = 7 (println if (< x 5) 0 else 1)','1\n'),('let f = fn (x) fn (y) (+ x y) (println ((f 2) 3))','5\n'),(rusp('x\\y\n世界\n'),'x\\y\n世界\n')],'github.com/roscale/rusp')

def oakbrink(s):
 return "(+ '' '"+s.replace('\\','\\\\').replace("'","\\'").replace('"','\\"')+"')\n"
