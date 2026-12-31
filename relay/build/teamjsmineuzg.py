def village(s):
 assert s.endswith('\n') and all(p for p in s[:-1].split('\n'))
 commands=['Call for the villager named Alan.','Teach Alan how to harvest wood.']
 for line in s[:-1].split('\n'):
  for j,part in enumerate(line.split("'")):
   if j:commands.append('Tell Alan to write the text "\'" on his scroll.')
   if part:commands.append("Tell Alan to write the text '"+part+"' on his scroll.")
  commands.append('Tell Alan to post his scroll on the Community Message Board.')
 assert len(commands)<1000
 return '\n'.join(commands)+'\n'
wrap={'village':village}
labels={'village':['Village','Village / QuickJS']}
tests=[('Call for the villager named Alan.\nTeach Alan how to harvest wood.\nTell Alan to write his occupation on his scroll.\nTell Alan to post his scroll on the Community Message Board.','lumberjack\n'),('Call for the villager named Ada.\nTeach Ada how to mine stone.\nTell Ada to write the 3rd letter on her scroll.\nTell Ada to write the 1st letter on her scroll.\nTell Ada to post her scroll on the Community Message Board.','ca\n')]
def register(reg):
 reg('village','qjs',['--std','--script','/tools/teamjsmineuzg-village.js'],tests,'github.com/Legend-of-iPhoenix/Village/tree/67ab172da0041aa7f756f518de169220447b771c')
