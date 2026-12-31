import json
def metta15(s):
    assert s.endswith('\n')
    return '(= (relay $x) (println! $x))\n!(relay '+json.dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'metta15':metta15}
labels={'metta15':['MeTTa','Deterministic grounded reduction subset / CPython WASI']}
def register(reg):
    reg('metta15','python',['-B','/tools/orbit15d/main.py'],[
       ('(= (square $x) (* $x $x)) !(println! (square 6))','36\n'),
       ('(= (pick True $a $b) $a) (= (pick False $a $b) $b) !(println! (pick (< 3 2) abc def))','def\n'),
       ('(= (get (pair $a $b)) $b) !(println! (get (pair 3 (+ 2 40))))','42\n'),
       ('(= (test $a $a) match) !(println! (test hello hello))','match\n'),
       (metta15('say "hi"; $x\\\n'),'say "hi"; $x\\\n')
    ],'github.com/trueagi-io/hyperon-experimental/blob/3f76dc460da6961f57f69f6c3e550c59c74ada83/docs/metta.md')
def ocaml(s):
    tag='relay'
    while '|'+tag+'}' in s:tag+='x'
    markers=[c for c in '@~^!#%+?;|' if c not in s][:2]
    assert len(markers)==2
    body='{'+tag+'|'+s.replace('"',markers[0]).replace('\\',markers[1])+'|'+tag+'}'
    for c,n in zip(markers,(34,92)):
        body=f"(String.concat (String.make 1 (Char.chr {n})) (String.split_on_char '{c}' {body}))"
    return 'let () = print_string '+body+'\n'
wrap['ocaml']=ocaml
