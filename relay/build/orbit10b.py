def ikkljoup(s):
    assert s.isascii() and "'" not in s and '\n' not in s and '\r' not in s
    return "con text: '"+s+"';usr:state[$text];\n"
wrap={'ikkljoup':ikkljoup}
labels={'ikkljoup':['Ikkljoup','Independent Ikl expression interpreter / CPython WASI']}
def register(reg):
    reg('ikkljoup','python',['-B','/tools/orbit10b/ikl.py'],[
      ('var n: 6; $n: *[$n 7];usr:state[$n];','42'),
      ("con msg: 'Ab';state: ++[string:low_case[$msg] string:cap_case[$msg] 3];",'abAB3'),
      ("var x: 'abab';state: string:sub[$x.'ab'.'X'];",'XX'),
      ("usr:state[==[string:size['three'] 5]];",'t'),
      (ikkljoup("x ; 42"),"x ; 42")],'esolangs.org/w/index.php?title=Ikkljoup&oldid=81337')
