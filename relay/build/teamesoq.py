def anyways(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 return 'There was this guy called '+s+'"Ow!" it said.\nThat\'s all folks!\n'
wrap={'anyways':anyways}
labels={'anyways':['Anyways','gusg21/anyways']}
def register(reg):
 reg('anyways','python',['-B','/tools/teamesoq/main.py'],[(anyways('6\n').replace('"Ow!"','When 7 happened!\n"Ow!"'),'42\n'),(anyways('hello\n').replace('"Ow!"','Then I forgot, 3!\nThere was this guy called no\nThen I remembered, 3!\n"Ow!"'),'hello\n')],'github.com/gusg21/anyways/tree/3485340e8ce42d9985d49d942b05aaf6b369c536')
