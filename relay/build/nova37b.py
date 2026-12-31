def encode(s):
    esc={i:'\\%03o'%i for i in [*range(32),127]}
    esc.update({34:'\\"',92:'\\\\',10:'\\n'})
    return 'main(){printf("%s","'+s.translate(esc)+'");}\n'
wrap={'minic37':encode}
labels={'minic37':['Minic','Minic parameter declarations, loops and formatted output / Python WASI']}
controls=[
('main(s,t,i=1){for(;i<101;++i)s+=t+=i;printf("%d\\n",s);}','171700\n'),
('main(c=65){for(;c<69;++c)putchar(c);}','ABCD'),
('main(t[4]="ABC",x=7){printf("%s %d",t,x*6);}','ABC 42'),
(encode('Hi\\\n"'),'Hi\\\n"')]
negative='main(a[1]="abc"){puts(a);}'
def register(reg):
    reg('minic37','python',['-B','/tools/nova37b/run.py'],controls,'esolangs.org/wiki/Minic')
