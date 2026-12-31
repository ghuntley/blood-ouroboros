import json
def encode(s):return '1: '+json.dumps(s)+'\n'
controls=[('1: "Hello, world!"','Hello, world!'),('1: id="a">"A"<br>\n2: id="b">"B"\n3: behave( set("a".ML,get("b")) )','B\nB'),('1: id="x">"!"\n2: id="b">"?"\n3: id="c">""\n4: behave( set("b".ML,get("x")) )\n5: behave( set("c".ML,get("b")) )','!!!'),(encode('a"b\\c\n'),'a"b\\c\n')]
bad='1: behave( set("a".ML,get("b")) )'
# registered
wrap={'markupl23':encode}
labels={'markupl23':['MarkupL','MarkupL numbered text markers, line breaks and in-place Interactive Script assignment subset / CPython WASI']}
def register(reg):reg('markupl23',"python",["-B","/tools/ivy50623f.py"],controls,'esolangs.org/w/index.php?title=MarkupL&oldid=191053')
