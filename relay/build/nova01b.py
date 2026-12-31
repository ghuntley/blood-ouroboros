import json
def imagej(s):
    assert s.isascii() and s.endswith('\n')
    return 'text = '+json.dumps(s[:-1])+';\nprint(text);\n'
wrap={'imagejmacro':imagej}
labels={'imagejmacro':['ImageJ Macro','Independent ImageJ Macro image and numeric subset / CPython WASI']}
controls=[
('newImage("a", "8-bit black", 5, 3, 1); setPixel(1, 2, 6*7); print(getPixel(1,2));\n','42\n'),
('newImage("b", "8-bit white", 4, 2, 1); for(i=0; i<getWidth(); i++){setPixel(i,0,i*i);} print(getPixel(3,0),getPixel(3,1));\n','9 255\n'),
('s="hello"; if(lengthOf(s)>3) print(toUpperCase(substring(s,1,4))); else print("empty");\n','ELL\n'),
('v=0; for(i=1;i<=5;i++) v=v+i; print(v);\n','15\n'),
(imagej('a"b\nc\\d\n'),'a"b\nc\\d\n')]
def register(reg):
    reg('imagejmacro','python',['-B','/tools/nova01b.py'],controls,'github.com/imagej/ImageJ/tree/a376e43fad41a7337f7f01433c9673ed376b40e6/ij/macro')
