def dwscript(s):
 return "Print('"+s.replace("'","''").replace("\n","'#10'")+"');\n"
wrap={'dwscript':dwscript}
labels={'dwscript':['DWScript','DWScript scalar statements on QuickJS']}
def register(reg):
 reg('dwscript','qjs',['--std','--script','/tools/comet48b.js'],[
 ('var x := 6; x := 7*x; PrintLn(x);','42\n'),
 ("var s := 'ab'; PrintLn(UpperCase(s)+s[1]);",'ABa\n'),
 ("Print(Length('can''t')); Print(#10);",'5\n')],'compendium.dwscript.net/lang/basics/strings')
negative='Print(y);'
