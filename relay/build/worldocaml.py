def ocaml(s):
 tag='relay'
 while '|'+tag+'}' in s:tag+='x'
 return 'let () = print_string {'+tag+'|'+s+'|'+tag+'}\n'
wrap={'ocaml':ocaml}
labels={'ocaml':['OCaml','@live-codes/ocaml 0.2.0 interpreter (js_of_ocaml on QuickJS)']}
def register(reg):
 reg('ocaml','qjs',['--std','--script','/tools/worldocaml/main.js'],[
 ('let () = print_int (6 * 7); print_newline ()\n','42\n'),
 ('let rec sum n = if n=0 then 0 else n + sum (n-1)\nlet () = print_int (sum 10)\n','55'),
 (ocaml('one\n|relay}two\n'),'one\n|relay}two\n')],
 'npmjs.com/package/@live-codes/ocaml/v/0.2.0')
