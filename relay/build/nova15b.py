import json
def emit(s):
    assert s.endswith('\n')
    return 'fn main() { print('+json.dumps(s[:-1],ensure_ascii=False)+'); }\n'
wrap={'legato':emit}
labels={'legato':['Legato','Original Legato numeric, closure and list subset / CPython WASI']}
tests=[
('fn main() { let sixth <- 1/6; print(sixth * 252); }','42\n'),
('fn make_multiplier(factor: int) -> lambda(int -> int) { ret lambda(x: int -> x * factor); } fn main() { let triple <- make_multiplier(3); print(triple(7)); }','21\n'),
('fn main() { let nums <- interval(1, 3, 1, true, true); let squares <- map(nums, lambda(x: int -> x ^ 2)); for x in squares { print(x); } }','1\n4\n9\n'),
('fn main() { let x <- "Legato"; if x[0] == "L" { print(f"Hello, {x}!"); } else { print("oops"); } }','Hello, Legato!\n'),
(emit('x "hello"\\\n2\n'),'x "hello"\\\n2\n')]
def register(reg):
    reg('legato','python',['-B','/tools/nova15b/legato.py'],tests,'esolangs.org/w/index.php?title=Legato&oldid=186703')
