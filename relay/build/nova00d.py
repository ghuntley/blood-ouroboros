def school(s):
 assert s.endswith('\n') and '"' not in s and '\r' not in s
 return "".join('PUSH("'+line+'",0);print(POP(0));\n' for line in s[:-1].split("\n"))
wrap={'school':school}
labels={'school':['School','School 1.0.1 matrix operations / CPython WASI']}
def register(reg):
 reg('school','python',['-B','/tools/nova00d/school.py'],[
 ('PUSH(42,0);ROTATE();print(PEEK(4));','42\n'),
 ('PUSH(12,1);DROP();PUSH("cat",2);print(COUNT());print(COUNT(1));POP();print(PEEK(1));','2\n1\n12\n'),
 ('push("hi",2);print(type(2));push(9,2);print(type(2));print(pop(2));print(count());','5\n4\n9\n0\n'),
 ('PUSH(73,1);PUSH(POP(1),3);print(PEEK(3));','73\n'),
 (school('a\\b\n'),'a\\b\n')],'esolangs.org/wiki/School')
