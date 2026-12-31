from goteaml import line
def wordofgod(s):
 assert '"' not in s
 return 'And God said Behold "'+line(s)+'" And it came to pass\n'
wrap={'wordofgod':wordofgod}
labels={'wordofgod':['Word of God','AurielSolaris/Word-Of-God']}
def register(reg):
 reg('wordofgod','goteamcmwordofgod',[],[('And God said\nLet there be input 2:1\nThou shalt input And 42\nBehold input\nAnd it came to pass','42\n'),(wordofgod('abc\n'),'abc\n')],'github.com/AurielSolaris/Word-Of-God')
from goteamcd import single
def scatter(s):return single(s)+' print\n'
