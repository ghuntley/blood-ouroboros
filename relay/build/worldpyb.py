def stevenx(s):
 assert s.endswith('\n')
 return 'DISPLAY "'+s[:-1].replace('\\','\\\\').replace('"','\\"')+'"\n'
wrap={'stevenx':stevenx}
labels={'stevenx':['Steven X','steven4461/StevenX']}
def register(reg):
 reg('stevenx','python',['-B','/tools/worldpyb/run.py'],[
 ('LET x BE 0\nREPEAT 7 TIMES\nSET x TO x + 6\nEND REPEAT\nDISPLAY x\n','42\n'),
 ('LET colors BE ["blue","green"]\nDISPLAY colors[1]\n','green\n'),
 (stevenx('He said "hello".\nA B\\n\n'),'He said "hello".\nA B\\n\n')
 ],'github.com/steven4461/StevenX')
