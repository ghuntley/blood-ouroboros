"""Click to Eleven 1.0 command emitter."""
import re
def encode(s):
    if any(c.isspace() and c not in ' \n' for c in s):raise ValueError('v1.0 lacks tab/CR commands')
    units=re.findall(r'[^ \n]+|[ \n]',s)
    lines=['text.clear']
    for item in units:
        lines.append('text.append.'+ ('newline' if item=='\n' else 'space' if item==' ' else 'string '+item))
    return '\n'.join(lines+['text.output',''])
wrap={'ctelang':encode}
labels={'ctelang':['CTELang','Local Click to Eleven v1.0 text and arithmetic subset / CPython WASI']}
controls=[
('variable.set x 6\nvariable.math.mul y x 7\ntext.append.variable y\ntext.output','42'),
('game.set.goal 20\ngame.set.clicks 7\ntext.clear\ntext.append.variable game.clicks\ntext.append.string /\ntext.append.variable game.goal\ntext.output','7/20'),
('variable.set n 0\nvariable.math.add n n 1\ntext.append.variable n\ncontrol.condition.lesser n 4 1\ncontrol.goto 2\ntext.output','1234'),
('text.append.string ab\ntext.append.variable text.length\ntext.output.string','ab2'),
(encode('one  two\nthree'),'one  two\nthree')]
def register(reg):
 reg('ctelang','python',['-B','/tools/atlas41c/run.py'],controls,'esolangs.org/w/index.php?title=CTELang&oldid=197886')
