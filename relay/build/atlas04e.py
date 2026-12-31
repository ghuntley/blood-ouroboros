import re
def numeral(x):
    if x<20:return 'ZERO ONE TWO THREE FOUR FIVE SIX SEVEN EIGHT NINE TEN ELEVEN TWELVE THIRTEEN FOURTEEN FIFTEEN SIXTEEN SEVENTEEN EIGHTEEN NINETEEN'.split()[x]
    if x>=100:head,rem='ONE HUNDRED',x-100
    else:head,rem='TWENTY THIRTY FORTY FIFTY SIXTY SEVENTY EIGHTY NINETY'.split()[x//10-2],x%10
    return head+(' '+numeral(rem) if rem else '')
def encode(s):
    assert s.isascii()
    out=['START']
    for chunk in re.split(r'([\x00-\x1f\x7f]|(?<!\S)(?:SET|PRINT|START|STOP|END|TRANSPOSE|CONCATENATE|CALCULATE|GO|SKIP)(?!\S))',s):
        if not chunk:continue
        middle=chunk.strip()
        allowed=middle and not (middle.isalpha() and middle.isupper()) and not middle.isnumeric() and not re.fullmatch('[A-Z ]+',middle)
        if allowed:
            a=chunk.index(middle)
            pieces=[*chunk[:a],middle,*chunk[a+len(middle):]]
        else:pieces=list(chunk)
        for piece in pieces:
            if len(piece)==1:
                out.append('SET n TO '+numeral(ord(piece))+' TRANSPOSE n TO X')
            else:out.append('SET X TO STRING '+piece)
            out.append('PRINT STRING X STOP')
    return ' '.join(out+['END'])
wrap={'telegram':encode}
labels={'telegram':['Telegram','Local spelled numerals, transposition and control flow / CPython WASI']}
controls=[
    ('prelude START SET X TO STRING Hello, world! PRINT STRING X STOP END','Hello, world!'),
    ('START SET x TO THREE STOP PRINT x STOP CALCULATE x MINUS ONE AND SET x TO IT STOP GO TO TWO IF x IS GREATER THAN ZERO STOP END','321'),
    ('START SET n TO SIXTY FIVE TRANSPOSE n TO A CONCATENATE STRINGS A A AND SET B TO IT PRINT STRING B TRANSPOSE B TO x PRINT x END','AA65'),
    ('START SET x TO ONE HUNDRED TWO SKIP IF x EQUALS ONE HUNDRED TWO PRINT x STOP CALCULATE x MODULO SEVEN AND SET y TO IT PRINT y END','4'),
    (encode(' STOP PRINT X\n\ta"b\n'),' STOP PRINT X\n\ta"b\n')]
def register(reg):
    reg('telegram','python',['-B','/tools/atlas04e/telegram.py'],controls,'esolangs.org/wiki/Telegram')
