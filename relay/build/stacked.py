from pathlib import Path
import sys
p=Path(sys.argv[1])/'src'
f=Path(__file__).resolve().parents[1]/'tools/stacked.js'
s='var prompt=()=>null,global=globalThis,window=globalThis,document={getElementById:()=>null};\n'
for name in 'decimal stdlib utf8 color icon table element turtle funcs map complex automata stacked'.split():
 s+=(p/(name+'.js')).read_text()+'\n;\n'
s+='stacked(std.in.readAsString(),{output:x=>std.out.puts(String(x))});\n'
f.write_text(s)
