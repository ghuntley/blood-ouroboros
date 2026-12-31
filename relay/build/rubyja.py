def jagram(s):
 assert s.endswith('\n') and '\r' not in s and 'JA_END' not in s and '__JQ__' not in s
 return "次を表示(<<'JA_END'.gsub('__JQ__','34'.を数値に変換.chr))\n"+s.replace('"','__JQ__')+"JA_END\n"
wrap={'jagram':jagram}
labels={'jagram':['Jagram','SamuraiT/jagram']}
def register(reg):
 reg('jagram','ruby',['--disable-gems','/tools/rubyja/main.rb'],[('次を表示(6 * 7)\n','42\n'),('もし(1 == 1, ならば) { 次を表示(9) }\n','9\n'),(jagram('a"b\\c🐍\n'),'a"b\\c🐍\n')],'github.com/SamuraiT/jagram')
