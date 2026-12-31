import json
def prolix(s):
    return '$io:write '+json.dumps(s,ensure_ascii=False)+';\n'
wrap={'prolix':prolix}
labels={'prolix':['Prolix','Prolix attributes and control flow / CPython WASI']}
def register(reg):
 reg('prolix','python',['-B','/tools/spire48612d/main.py'],[
 ('$io:write "Hello, World!\\n";','Hello, World!\n'),
 ('$math:result 1; loop 3 { $math:mul $math:result 2; } $io:write $math:result :write "!";','8!'),
 ('class vars; vars $vars; $vars:x 6; $math:eq $vars:x 6; if $math:result { $io:write "yes"; } if 0 { $io:write "no"; }','yes')
 ],'esolangs.org/w/index.php?oldid=121659')
