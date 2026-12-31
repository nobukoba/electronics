"""Render the peak port-to-port matrix directly from the windowed waves."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFont, ImageDraw
S=np.load('network.npz')['windowed']
a=20*np.log10(np.maximum(abs(S),1e-12))
def port(i):return ('IN' if i<8 else 'OUT')+str(1+i%8//2)+('b' if i%2 else 'c')
im=Image.new('RGB',(1700,1020),'#F7FAFC');d=ImageDraw.Draw(im)
ink='#112D43';grey='#466780'
def txt(x,y,t,size=18,color=ink,bold=False,anchor='mm'):
    font=ImageFont.truetype('C:/Windows/Fonts/YuGoth'+('B' if bold else 'M')+'.ttc',size)
    d.text((x,y),t,fill=color,font=font,anchor=anchor)
txt(40,55,'TTL2NIM   /   Rev M   ＋   M54F　　全16ポートの結合',35,ink,True,'lm')
txt(40,109,'列が励振側、行が受信側。 各周波数帯での最大値 [dB]。　c = ケーブル側、b = 基板側。　黒枠は同一端子の反射と伝送。',21,grey,False,'lm')
anchors=np.array([[9,25,48],[30,63,110],[0,133,147],[102,208,181],[255,208,80],[255,247,207]])
def col(z):return tuple(int(np.interp(z,np.arange(6)*20-100,a)) for a in anchors.T)
for n,x0 in enumerate((113,948)):
    b=a[:,:,:100 if n==0 else 500].max(axis=2)
    txt(x0+337,163,'10 MHz 〜 '+('1' if n==0 else '5')+' GHz',24,ink,True)
    for k in range(16):
        txt(x0+21+42*k,209,port(k),12,ink,True)
        txt(x0-39,252+42*k,port(k),16,ink,True)
        for j in range(16):
            v=b[k,j];x=x0+j*42;y=231+k*42
            d.rectangle((x,y,x+40,y+40),fill=col(v))
            txt(x+20,y+21,str(round(v)),15,'white' if v< -48 else ink,True)
    for k in range(8):
        x=x0+84*k;y=231+84*k
        d.rectangle((x-1,y-1,x+83,y+83),outline=ink,width=3)
    d.line((x0+335,230,x0+335,902),fill='white',width=4)
    d.line((x0,566,x0+671,566),fill='white',width=4)
for i in range(501):d.line((50+i,935,50+i,951),fill=col(i/5-100))
for i in range(6):txt(53+i*100,977,str(20*i-100),18,grey)
txt(615,959,'50 Ω受動モデル。信号変換利得を含まない。各セルの最大値は異なる周波数で生じ得る。',20,ink,False,'lm')
im.save('matrix.png')
