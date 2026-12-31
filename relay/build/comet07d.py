import re
import orbit14a
def packet(s):
    return ''.join('([chr|'+str(ord(t))+'|])' if t in ('"','\n') else orbit14a.parenthesys(t) for t in re.split('(["\n])',s) if t)
def grammar(s):
    assert '"' not in s and '\n' not in s
    return 'a sentence ends with "'+s+'"\n'
wrap={'gramrules':grammar,'parenthesys':packet}
labels={'gramrules':['Made up grammar rules','Sentence stack interpreter / Python WASI']}
negative={'gramrules':'please, dont do this:\nplease, no'}
def register(reg):
    reg('gramrules','python',['-B','/tools/comet07d/main.py'],[
      ('please, no','please, no'),
      ('complete sentences have 6 words\ncomplete sentences have 5 words\nnever subtract words together\nthese grammar tips are good','-1'),
      ('complete sentences have 3 words\nplease, dont do this:\nand never repeat yourself\nthese grammar tips are good\ncomplete sentences have 1 words\na word should not have more than 2 letters\nnever subtract words together\nok?!','321'),
      ('no sentence should start with "test"\nthese grammar tips are good','test'),
      (grammar('Hello world'),'Hello world')
    ],'esolangs.org/w/index.php?title=Made_up_grammar_rules&oldid=131608')
