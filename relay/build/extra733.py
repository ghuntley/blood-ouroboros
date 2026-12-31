from test import run
cases=[
 ('simplescript', 'var x = 6; println(x * 7);', '42\n'),
 ('tinyscript', 'x := 6; x * 7', '42'),
 ('uni', "'sq [dup *] def 7 sq 7 -", '42'),
 ('openjd', '[x * 7 for x in [5,6,7]][1]', '42'),
 ('pine', 'double(x) => x * 2\noutput = double(21)\n', '42'),
 ('somni', 'fn double(x: int) -> int { return x * 2; } fn main() -> int { return double(21); }', '42'),
 ('syms', '8 4+>', '12\n'),
 ('pylons', '84+', '[12]\n'),
 ('klein', '"ABC"!x@', 'ABC\n'),
 ('dstack', 'a7a2ck', 'H'),
 ('fission', 'R"abc"N;', 'abc\n'),
 ('roop', '"a\\nb"\nh', 'a\nb '),
]
for n,src,expected in cases:
 result=run(n,src.encode())
 assert result==expected.encode(),(n,expected,result)
 print('PASS',n,repr(src),repr(result))
