import sys
BR = {1:[0,32,40,48,56,64,80,96,112,128,160,192,224,256,320],2:[0,8,16,24,32,40,48,56,64,80,96,112,128,144,160]}
SR = {1:[44100,48000,32000],2:[22050,24000,16000]}
def dur(path):
    data = open(path,'rb').read()
    i = 0; total = 0.0; n=0
    # skip ID3v2
    if data[:3]==b'ID3':
        size = ((data[6]&0x7f)<<21)|((data[7]&0x7f)<<14)|((data[8]&0x7f)<<7)|(data[9]&0x7f)
        i = 10+size
    while i < len(data)-4:
        if data[i]==0xFF and (data[i+1]&0xE0)==0xE0:
            ver = (data[i+1]>>3)&3; layer=(data[i+1]>>1)&3
            br = (data[i+2]>>4)&15; sr=(data[i+2]>>2)&3; pad=(data[i+2]>>1)&1
            if ver in (2,0) or layer!=1 or br in (0,15) or sr==3:
                i+=1; continue
            mpeg1 = ver==3
            bitrate = BR[1 if mpeg1 else 2][br]*1000
            samp = SR[1 if mpeg1 else 2][sr]
            spf = 1152 if mpeg1 else 576
            flen = int(spf/8*bitrate/samp + pad)
            total += spf/samp; n+=1
            i += flen
        else:
            i+=1
    return total, n
for p in sys.argv[1:]:
    t,n = dur(p)
    print(f"{p}: {t:.1f}s ({t/60:.2f} min), frames={n}")
