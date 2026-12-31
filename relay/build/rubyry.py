def halunke(s):
 assert s.endswith('\n') and not s.endswith('\n\n') and 'HDQ_' not in s
 return '(stdio puts ("'+s[:-1].replace('"','HDQ_')+'" replace "HDQ_" with (("" inspect) replace (Regexp from ".$") with "")))\n'
wrap={'halunke':halunke}
labels={'halunke':['Halunke','halunke 0.10.1']}
def register(reg):
 reg('halunke','ruby',['--disable-gems','/tools/rubyry/main.rb'],[('(stdio puts (6 * 7))\n','42\n'),('(stdio puts ("abc" reverse))\n','cba\n'),(halunke('a"b\\c🐍\n'),'a"b\\c🐍\n')],'rubygems.org/gems/halunke/versions/0.10.1')
