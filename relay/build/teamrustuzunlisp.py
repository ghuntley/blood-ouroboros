def unlisp(s):
 assert s.isascii() and s.count('"')%2==0
 return ''.join(('(print "' if i%2 else '(stdout-write "')+p+'")\n' for i,p in enumerate(s.split('"')) if p or i%2)
wrap={'unlisp':unlisp}
labels={'unlisp':['Unlisp','OlegTheCat/unlisp']}
def register(reg):
 reg('unlisp','teamrustuzunlisp',[],[('(println (+ 35 7))','42\n'),('(println (let ((x 5) (y x)) (+ x y)))','10\n'),('(stdout-write (if nil "No" "Yes"))','Yes'),('(print "Hi")','"Hi"')],'github.com/OlegTheCat/unlisp')
