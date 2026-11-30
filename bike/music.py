from adafruit_clue import clue
import board
import time

r = 2.0**(1.0/12.0)

C = 262
Cs = round(r*C)
Db = Cs
D = round(r**2*C)
Ds = round(r**3*C)
Eb = Ds
E = round(r**4*C)
F = round(r**5*C)
Fs = round(r**6*C)
G = round(r**7*C)
Gs = round(r**8*C)
Ab = Gs
A = round(r**9*C)
As = round(r**10*C)
Bb = As
B = round(r**11*C)
c = round(2*C)
cs = round(r*c)
db = cs
d = round(r**2*c)
ds = round(r**3*c)
eb = ds
e = round(r**4*c)
f = round(r**5*c)
fs = round(r**6*c)
g = round(r**7*c)
gs = round(r**8*c)
ab = gs
a = round(r**9*c)
ash = round(r**10*c)
bb = ash
b = round(r**11*c)

def note(n,d=0.1):  # play a single note, default duration 250 ms
    clue.play_tone(n,round(2.0*d))

def play(s): # take in a string of notes and play them
    for n in s:
        note(eval(n))

def playList(list): # take in a list of (note,duration) pairs and play them
    for n,d in list:
        print (n, d)
        note(n, d)

# Amazing Grace!!
AG = 'GcecedcAGGcecedggggeggggecGAcAGGceceeedccc'

t = .125
q = .250
h = .500
w = 1.000
AGD = [(G,q), (c,h), (e,t), (c,t), (e,h), (d,q), (c,h), (A,q), (G,h), (G,q), (c,h), (e,t), (c,t), (e,h), (d,q), (g,4*q), (e,q), (g,h), (g,t), (e,t), (c,h), (G,q), (A,h), (c,t), (A,t), (G,h), (G,q), (c,h), (e,t), (c,t), (e,h), (d,q), (c,1.5*w)]
playList(AGD)