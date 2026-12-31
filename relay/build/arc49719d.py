import re
def enc(s):
 assert s.isascii() and s.endswith('\n')
 return 'TYPE "'+re.sub('[\x00-\x1f"]',lambda m:'"+ASCII('+str(ord(m[0]))+')+"',s[:-1])+'";\n'
wrap={'mlab19':enc}
labels={'mlab19':['MLAB','MLAB DO-file scalars, conditional execution and TYPE / CPython WASI']}
controls=[('K=0; IF K=0 THEN TYPE "zero" ELSE V=1/K;','zero\n'),('X=2^3+5*4; IF X>30 THEN TYPE "big" ELSE TYPE "small";','small\n'),('TYPE "A"+ASCII(66)+"C";','ABC\n'),(enc('xyz\n'),'xyz\n')]
reject='IF 1 TYPE "error";'
def register(reg):reg('mlab19','python',['-B','/tools/arc49719d/main.py'],controls,'www.civilized.com/files/bguideman.pdf')
