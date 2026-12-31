def script(s,cmd='format page 1',rules=''):
 return 'page 1: "'+s+'"\n----\n'+rules+'----\nchecklist:\n'+cmd+'\nsee page 1\npage 1 to 404 redirect\n'
def emit(s):
 assert '~~Q~~' not in s and '<br>' not in s
 return script(s.replace('\n','<br>').replace('"','~~Q~~'),'avoid x by rewriting as " at page 1\nformat page 1','x owns ~~Q~~\n')
controls=[(script('batbat','avoid op by rewriting as c at page 1','op owns b\n'),'catcat'),(script('ababa','censor page 1','x owns ab\n'),'████a'),(emit('a\nb'),'a\nb')]
negative=script('x','see page 9')
labels={'stiyal14':['Sorry the image you are looking for is copyrighted lol','Independent subset interpreter / CPython WASI']}
wrap={'stiyal14':emit}
def register(reg):reg('stiyal14','python',['-B','/tools/arc49714b/main.py'],controls,'esolangs.org/w/index.php?title=Sorry_the_image_you_are_looking_for_is_copyrighted_lol&oldid=136445')
