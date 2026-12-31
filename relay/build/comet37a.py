def encode(s):
    esc={i:'\\u%04x'%i for i in [*range(32),127]}
    esc.update({34:'\\"',92:'\\\\',10:'\\n'})
    return 'stdout.Display("'+s.translate(esc)+'");\n'
wrap={'bob37':encode}
labels={'bob37':['Bob','David Betz Bob expression and function subset / Python WASI']}
controls=[
('define twice(x){return x+x;} stdout.Display(twice(21));','42'),
('define f(x,y){local z=x*y; return z+1;} stdout.Display(f(2,3)," ",f(3,4));','7 13'),
('n=3; n=n*10; stdout.Display("n=",n);','n=30'),
(encode('Hi\\\n"'),'Hi\\\n"')]
negative='stdout.Display(missing);'
def register(reg):
    reg('bob37','python',['-B','/tools/comet37a/run.py'],controls,'github.com/dbetz/bob')
