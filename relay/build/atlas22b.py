import json
def main(s):
    return 'class Main { private static void Main(self) { '+s+' } }\n'
def emit(s):
    return main('write('+json.dumps(s)+');')
wrap={'schaftenstein':emit}
labels={'schaftenstein':['Schaftenstein','Original interpreter for Schaftenstein Main methods / CPython WASI']}
controls=[
(main('var x := 7; while (x > 4) { write(x); x := x - 1; }'),'765'),
(main('var total := 0; for (i in [1, 2, 3]) { total := total + i; } write(total * 7);'),'42'),
(main('var a := 5; if (a < 2) { write("a"); } elif (a == 5) { write("b"); } else { write("c"); }'),'b'),
(emit('Hello "world"!\n'),'Hello "world"!\n')]
def register(reg):
    reg('schaftenstein','python',['-B','/tools/atlas22b/schaftenstein.py'],controls,'esolangs.org/w/index.php?title=Schaftenstein&oldid=164391')
