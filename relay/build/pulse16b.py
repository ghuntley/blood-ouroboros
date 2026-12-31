import re
def encode(t):
    assert t.isascii()
    return ''.join('84*2+,' if x=='"' else '"'+x+'"cp' for x in re.findall('[^"]+|"',t))
wrap={'golferdream':encode}
labels={'golferdream':['GolferDream','Independent stack, box and control flow subset / CPython WASI']}
controls=[('3[#.1-]$','321'),('6@7`*.','42'),('12O3P\\o','321'),('0(7.)(6.)$1(3.)(9.)','79'),('"!dlroW ,olleH"p','Hello, World!'),(encode('ab"cd\n'),'ab"cd\n')]
negative='3[#.'
def register(reg):reg('golferdream','python',['-B','/tools/pulse16b/golf.py'],controls,'esolangs.org/wiki/GolferDream')
