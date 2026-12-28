"""python3 duck.py generates duck.bmp. python3 duck.py file.bmp extracts audio."""
import math, struct, sys, wave
from pathlib import Path

W,H=639,1100
def sound(data):
    if data[:2]!=b'BM' or struct.unpack_from('<iiHHI',data,18)!=(W,H,1,24,0):
        raise ValueError('Expected 639 × 1100 uncompressed 24-bit BMP')
    start=struct.unpack_from('<I',data,10)[0]
    return b''.join(data[i+1917:i+1920] for i in range(start,start+H*1920,1920))

def quack(i):
    t=i/8000
    f=math.tau*(185*t+10*(1-math.exp(-30*t))-125*t*t)
    a=min(1,t*120)*max(0,1-t/.394)**.68
    v=sum(math.sin(k*f+.08*k*k)*(.65 if k in (3,4,8,9) else .19) for k in range(1,14))
    return int(128+110*a*math.tanh(v))

def pixel(x,y):
    c='95dceb' if y<43 else '49baca'
    if (y in (12,13) and 3<x<12) or (y==9 and 26<x<35): c='e0faf6'
    if (y in (48,56) and 1<x<16) or (y in (52,62) and 21<x<37): c='99edec'
    if ((x-19)/16)**2+((y-45)/3)**2<1: c='22899f'
    def oval(cx,cy,w,h): return ((x-cx)/w)**2+((y-cy)/h)**2<=1
    if oval(18,37,13,9) or oval(23,26,9,9) or (4<x<14 and 30+(x-5)*.6<y<38):
        c='ffda43' if y<41 else 'f8a227'
        if oval(20,21,3,1.3): c='fff597'
        if oval(27,25,1.5,2): c='132538'
        if x==27 and y==24:c='ffffff'
        if oval(15,37,7,4): c='ffb12b' if y>=38 else 'ffed70'
    if oval(32,29,5,2.4):c='f96b25' if y>=29 else 'ff942b'
    return bytes.fromhex(c)[::-1]

def generate():
    header=struct.pack('<2sIHHIIiiHHIIiiII',b'BM',54+1920*H,0,0,54,40,W,H,1,24,0,1920*H,0,0,0,0)
    rows=[b''.join(pixel(x,y)*16 for x in range(40))[:1917] for y in range(69)]
    audio=bytes(map(quack,range(3300)))
    Path('duck.bmp').write_bytes(header+b''.join(rows[(1099-i)//16]+audio[i*3:i*3+3] for i in range(H)))

if __name__=='__main__':
    if len(sys.argv)==1: generate()
    else:
        path=Path(sys.argv[1])
        with wave.open(str(path.with_suffix('.wav')),'wb') as out:
            out.setparams((1,1,8000,0,'NONE','NONE'))
            out.writeframes(sound(path.read_bytes()))
