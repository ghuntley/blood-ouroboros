def phl10(s):
 assert s.endswith('\n') and s.strip()==s[:-1] and not any(c in s[:-1] for c in '[](),;\n')
 return 'main[println('+s[:-1]+')]\n'
wrap={'phl10':phl10}
labels={'phl10':['PHL 1.0','Original Proceed High Language 1.0 / CPython WASI']}
def register(reg):
 reg('phl10','python',['-B','/tools/atlas19d/main.py'],[
 ('main[set(A,6);set(B,7);println(mul(get(A),get(B)))]','42\n'),
 ('inc[set(n,add(get(n),1))] main[set(n,0);inc();inc();println(strCat(x,get(n)))]','x2\n'),
 ('main[set(I,0);loop[if(get(I)<3,[println(get(I));set(I,add(get(I),1));loop()],[]) ]()]','0\n1\n2\n'),
 ('main[if(1==0,[println(bad)],[print(right)])]','right'),
 (phl10('Hello World!\n'),'Hello World!\n')
 ],'esolangs.org/w/index.php?title=PHL_1.0&oldid=115674')
