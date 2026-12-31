def encode(s):
 assert s.isascii() and "'" not in s
 return "print '"+s+"':"
wrap={'rpp_clever':encode}
labels={'rpp_clever':['R++','Cleverxia R++ string programming language / Python WASI']}
controls=[
 ("define @1='apple':print 'p&x'/@1:print @1>'p':",'axxlele'),
 ("define @0='x':while @0{print @0:@0=%@0:}:print %'':",'x1'),
 ("define @a='left',@b='right':if @a<'z' then {print @a+@b:}:","leftright"),
 ("goto ;7:print 'no':define ;7:output 'ok':",'ok'),
 ("print 'abc'<'ab':print 'x'>'x':print %('a'>'a'):",'01'),
 (encode('A: B+\nC{"D"}'),'A: B+\nC{"D"}')]
def register(reg):reg('rpp_clever','python',['-B','/tools/atlas39c/strings.py'],controls,'esolangs.org/w/index.php?title=R%2B%2B&oldid=140030')

def frosty(s):
 import atlas39b
 if "'" not in s:return atlas39b.encode(s)
 # End the current list append, use the integer value for an apostrophe,
 # and concatenate the next list-building program before the final output.
 return '+0/39/'.join(atlas39b.encode(t)[:-3] if t else '' for t in s.split("'"))+'!0/'

def fakeasm(s):
 import atlas39a
 # The earlier decoder language reserves colons. Emit these through WCA.
 return "LAC 58\nWCA\n".join(atlas39a.encode(chunk)[:-4] for chunk in s.split(':'))+"STP\n"
