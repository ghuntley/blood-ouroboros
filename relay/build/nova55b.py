def main(s):
 return 'PROC main()\n'+s+'\nENDPROC\n'
def amigae(s):
 t=s.translate({92:r'\\',39:r'\a',34:r'\q',10:r'\n',13:r'\b',9:r'\t'})
 return main("WriteF('"+t+"')")
wrap={'amigae':amigae}
labels={'amigae':['Amiga E','Original procedure and WriteF interpreter / WASI Python']}
def register(reg):
 reg('amigae','python',['-B','/tools/nova55b/run.py'],[
 (main("WriteF('\\d,\\d',1+3*3,1+(3*3))"),"12,10"),
 (main("DEF x\nx:=1\nWHILE x<=4\nWriteF('\\d ',x)\nx:=x+1\nENDWHILE"),'1 2 3 4 '),
 (main("fred()\nfred()")+"PROC fred()\nWriteF('\\d\\n',6*7)\nENDPROC\n",'42\n42\n'),
 (main("DEF a,b\na:=5\nb:=a-2\nWriteF('\\d\\n',a*b)"),"15\n"),
 (amigae("a'bc\\n\"\n"),"a'bc\\n\"\n")],'cshandley.co.uk/JasonHulance/beginner_toc.html')
