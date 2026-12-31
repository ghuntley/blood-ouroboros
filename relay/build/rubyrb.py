def perl(s):
 assert s.isascii()
 delim=next(x for x in "!~|^?:;,=@%#\x1f" if x not in s)
 return "print q"+delim+s.replace('\\','\\\\')+delim+";\n"
wrap={'perl':perl}
labels={'perl':['Perl 5','Peruby (subset)']}
def register(reg):
 reg('perl','ruby',['--disable-gems','/tools/rubyrb/perl.rb'],[('print 6*7;','42'),('print uc("hello");','HELLO'),('print "abc" . "def";','abcdef')],'github.com/ydah/peruby')
