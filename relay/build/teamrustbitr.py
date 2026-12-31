def bitscript(s):
 assert not any(c in s for c in ['#','{','}','\\n'])
 return "disp '"+s.replace('\n','\\n')+"'\n"
wrap={'bitscript':bitscript}
labels={'bitscript':['BitScript','bitr']}
def register(reg):
 reg('bitscript','teamrustbitr',[],[("dclr x 2 1\ndisp '{AND(x[0]x[1])}'",'1'),("disp '{NOT(110)}'",'001'),("disp '{XOR(11)}'",'0'),("disp 'Hi\\n'",'Hi\n')],'github.com/siriusmart/bitr')
