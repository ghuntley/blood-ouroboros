def cable(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and '"' not in s
 return '[Print "'+s[:-1]+'"][Newline]\n'
wrap={'cable':cable}
labels={'cable':['Cable','Original deque interpreter / Python WASI']}
def register(reg):
 reg('cable','python',['-B','/tools/orbit19c/main.py'],[
 ('[A = 3][Duplicate A][Append [Print "*"][Newline]][Print "Wow"]','*\n*\n*\nWow'),
 ('[A = 5][B = 5][Print A+B][Newline][Print (A+B)]','55\n10'),
 ('[A = 1][Duplicate 3][Append [Print A][A += 1]]','123'),
 ('[A = "test"][Upper A][If A != "TEST"][Delete][Print A]','TEST'),
 (cable('hi [both]\n'),'hi [both]\n')
 ],'esolangs.org/w/index.php?title=Cable&oldid=172106')
