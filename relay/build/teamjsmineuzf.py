def viet(s):
 assert s.endswith('\n')
 parts=s[:-1].split("'")
 assert len(parts)<128
 return "in " + ("+"+chr(34)+chr(39)+chr(34)+"+").join(chr(39)+part+chr(39) for part in parts)+"\n"
wrap={'viet':viet}
labels={'viet':['Viet','viet-lang / QuickJS']}
def register(reg):
 reg('viet','qjs',['--std','--script','/tools/teamjsmineuzf-viet.js'],[('biến n = 6\nin n*7','42\n'),('hàm sq(x)\n trả x*x\nxong\nin sq(8)','64\n')],'github.com/viet-lang/viet/tree/bf335d4714df3bf25289e98b45335f2d0e1b4eb6')
