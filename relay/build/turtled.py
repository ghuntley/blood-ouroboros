def turtled(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 return '$^%"'+s[:-1].replace(chr(92),chr(92)*2).replace('"',chr(92)+'"')+'"\n'
wrap={'turtled':turtled}
labels={'turtled':['Turtlèd','Turtl-d on CPython']}
def register(reg):
 reg('turtled','python',['-B','/tools/turtled.py'],[("'Ar'B",'AB\n'),("'Ad'B",'A\nB\n'),('"abc"l\'X','aXc\n')],'github.com/Destructible-Watermelon/Turtl-d')
