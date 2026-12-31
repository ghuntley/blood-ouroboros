"""Csub emits text through its intrinsic write operation."""
def csub(s):
 assert s.isascii() and '\0' not in s
 escapes={92:r'\\',34:r'\"',10:r'\n',13:r'\r',9:r'\t'}
 return 'int main(){write("'+s.translate(escapes)+'");}\n'
wrap={'csub':csub}
labels={'csub':['Csub','Local recursive Csub evaluator / CPython WASI']}
def register(reg):
 reg('csub','python',['-B','/tools/atlas35a/csub.py'],[
 ('int main(){int a=1,b=2;while(a<8){a=a+b;write(a);}}','3579'),
 ('int mul(int a,int b){if(b<1){return 0;}return a+mul(a,b-1);}int main(){write(mul(6,7));}','42'),
 ('int main(){int a=3;if(a>4){write(9);}else{write(a-8);}}','-5'),
 (csub('A"\\B\nX'),'A"\\B\nX')],'esolangs.org/w/index.php?title=Csub&oldid=161228')
bad=['int main(){write(2*4);}','int main(){write(nope);}', 'int main(){write(1);}junk']
