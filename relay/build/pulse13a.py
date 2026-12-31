def fg(s):
 assert s.isascii()
 return "(out '"+s.replace('\\','\\\\').replace("'","\\'").replace('\n','\\n')+"')\n"
wrap={'fg':fg}
labels={'fg':['Fg','NutronStar45 procedure and value subset / CPython WASI']}
negative=('(out (missing 5))','unknown procedure')
def register(reg):
 reg('fg','python',['-B','/tools/pulse13a/fg.py'],[
 ('(out (mul (add 3 4) 6))','42'),
 ('({ (var "input" str) (set (ref "input") "1") (if (eq input "0") { (out "no") } (eq input "1") { (out "yes") }) })','yes'),
 ('(out (not (lt 7 3)))','true'),
 (fg("Won't\nstop"),"Won't\nstop")
 ],'esolangs.org/w/index.php?title=Fg&oldid=118906')
