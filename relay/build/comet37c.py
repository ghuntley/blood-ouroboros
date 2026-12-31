def encode(s):
    esc={i:'" & numToChar('+str(i)+') & "' for i in [*range(32),34,127]}
    esc.update({34:'" & quote & "',10:'" & cr & "'})
    return 'on mouseUp\nput "'+s.translate(esc)+'" into card field 1\nend mouseUp\n'
wrap={'supt37':encode}
labels={'supt37':['SuperTalk','SuperCard mouseUp and card field 1 output subset / Python WASI']}
controls=[
('on mouseUp\nrepeat for each item x in "A,B,C"\nput x before card field 1\nend repeat\nend mouseUp','CBA'),
('on mouseUp\nrepeat with n = 3 down to 1\nput n after answerText\nend repeat\nput answerText into card field 1\nend mouseUp','321'),
('on mouseUp\nput "hey" into s\nput s & quote & s into card field 1\nend mouseUp','hey"hey'),
('on mouseUp\nput "x" into card field 1\nput numToChar(65) after card field 1\nend mouseUp','xA'),
(encode('Hi\\\n"'),'Hi\\\n"')]
negative='on mouseUp\nput "abc" into\nend mouseUp'
def register(reg):
    reg('supt37','python',['-B','/tools/comet37c/run.py'],controls,'rosettacode.org/wiki/99_bottles_of_beer#SuperTalk')
