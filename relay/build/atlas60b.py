def encode(s):
 assert s.endswith('\n')
 return "".join('48*2+Uo'.join('"'+x+'"o' for x in row.split('"'))+'aUo' for row in s[:-1].split("\n"))+"X\n"
wrap={'plusoutput':encode}
labels={'plusoutput':['+Output','Independent +Output two-stack grid subset / Python WASI']}
def register(reg):
 reg('plusoutput','python',['-B','/tools/atlas60b/run.py'],[('6m)7*oX','42'),('v   \n>ab+oX','21'),('"Left""Right"+loX','9'),(encode('A"B\\c\n'),'A"B\\c\n')],'esolangs.org/w/index.php?title=%2BOutput&oldid=132022')
