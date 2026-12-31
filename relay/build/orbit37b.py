D='__INSERT_TABLE__'
CODES={i:str(i)+'.' for i in range(128)}
def emit(s):
    assert s.isascii()
    return s.translate(CODES)
class Program(str):pass
def branch(s):
    x=Program(D.join(emit(t) for t in s.split(D)));x.payload=s
    return x
def ocaml(item):
    from orbit15d import ocaml as parent
    if not isinstance(item,Program):return parent(item)
    core=parent(item.payload).removeprefix('let () = print_string ').rstrip()
    return "let () = let s = "+core+" in let b = Buffer.create 4096 in String.iter (fun c -> Buffer.add_string b (string_of_int (Char.code c)); Buffer.add_char b '.') s; print_string (Buffer.contents b)\n"
wrap={'hnbranch':branch}
labels={'hnbranch':['Branch','Local HyperNeutrino binary-tree machine / CPython WASI']}
tests=[
 (r'/6^\7^*#','42'),('3[#{]','321'),(r'0?65.^1?66.','AB'),
 ('14N9#n#','914'),('42A/6#^a#','642'),(r'/4^\5^+b#c#a#','459'),
 ('7"^#8/;#','78'),(branch('Hi!\n'),'Hi!\n')]
def register(reg):
    reg('hnbranch','python',['-B','/tools/orbit37b/branch.py'],tests,'esolangs.org/w/index.php?title=Branch&oldid=98269')
