"""BS-01 and BS-03. Both use the same hip and ankle conventions."""
from forge import *

def vanguard(m):
    hips=m.part('Pelvis',m.root,(0,0,1.43))
    hips.box(DARK,(0,0,1.425),(1.4,.64,.39),.14)
    hips.box(STEEL,(0,0,1.64),(.85,.69,.32),.15,1)
    hips.box(TEAM,(0,-.35,1.42),(.73,.22,.345),.075,1,tilt=-15)
    hips.rod(INK,(0,0,1.60),(0,0,1.96),.49,12)
    yaw,pitch=m.gun(hips,'Ground',(0,0,2.24))
    yaw.shell(DARK,[(-.74,0,2.14,.73,.47),(-.29,0,2.22,1.50,.90),
                    (.46,0,2.22,1.43,.89),(.71,0,2.31,.96,.62)])
    yaw.shell(TEAM,[(-.88,0,2.27,.59,.28),(-.44,0,2.32,1.44,.63),
                    (.05,0,2.35,1.49,.61)],.22)
    yaw.box(INK,(0,-.866,2.285),(.465,.054,.135),.016,1)
    yaw.box(LAMP,(0,-.902,2.29),(.35,.023,.052),level=1)
    yaw.box(DARK,(0,.65,2.49),(1.22,.47,.90),.12,1)
    yaw.box(BONE,(0,.64,2.83),(1.185,.50,.28),.10,1)
    yaw.slits(0,.64,2.974,.66)
    # A recessed cyclops visor under a forward-jutting brow.
    head=m.part('Optics',yaw,(0,-.12,2.64))
    head.box(INK,(0,-.169,2.80),(.80,.72,.464),.155)
    head.shell(BONE,[(-.68,0,2.973,.62,.088),(-.30,0,3.035,.923,.252),
                     (.233,0,3.008,.791,.241)],.24)
    head.box(LAMP,(0,-.539,2.81),(.527,.066,.102),.022)
    head.box(TEAM,(0,-.25,3.155),(.19,.35,.03),.02,1,tilt=-4)
    waves(head,'idle_loop','rz',13)
    waves(head,'move_loop','z',.023,0,2)
    for s,label in [(-1,'L'),(1,'R')]:
        leg(m,hips,s,(s*.585,0,1.427),(s*.644,.325,.828),(s*.713,-.025,.229),
            label,0 if s==1 else .5,.285)
        x=s*1.101
        yaw.box(INK,(x,.04,2.30),(.564,.87,.81),.128)
        yaw.shell(BONE,[(-.666,x,2.571,.665,.294),(-.344,x,2.677,.891,.618),
                         (.373,x,2.673,.869,.645),(.638,x,2.61,.712,.39)],.22)
        yaw.box(TEAM,(x,.009,2.981),(.627,.687,.092),.112,bevel=.023)
        yaw.mark(x,-.017,3.029,.425)
        yaw.slits(x,.178,3.031,.286,2,.063,INK)
        yaw.box(TEAM,(s*1.511,.057,2.661),(.115,.573,.336),.044,1,tilt=-9)
        yaw.box(DARK,(x,-.668,2.583),(.477,.042,.136),.009,0)
        yaw.box(LAMP,(x,-.694,2.583),(.357,.029,.058),level=0)
        pitch.hub(x+s*.26,-.011,2.203,.259,s)
        pitch.box(STEEL,(x,.052,2.02),(.562,.641,.70),.079)
        pitch.shell(DARK,[(-.978,x,1.935,.526,.383),(-.66,x,1.935,.661,.556),
                          (.292,x,1.967,.60,.62)])
        pitch.box(TEAM,(x,-.538,2.142),(.615,.78,.204),.105,1)
        pitch.box(BONE,(x+s*.289,-.448,1.979),(.098,.758,.368),.034,1,tilt=7)
        pitch.slits(x,-.531,2.25,.29,3,.14)
        for j in range(3):
            pitch.box(STEEL,(x+s*.342,-.649+j*.119,1.975),(.034,.051,.221),level=0,tilt=-19)
        bolt=m.part('PlasmaSlide'+label,pitch,(x,-.89,1.939))
        bolt.rod(INK,(x,-.82,1.94),(x,-1.82,1.94),.212,10)
        for y in [-1.102,-1.332]:
            bolt.rod(STEEL,(x,y,1.94),(x,y-.129,1.94),.25,10,level=1)
            bolt.rod(LAMP,(x,y-.13,1.94),(x,y-.174,1.94),.226,10,level=0)
        bolt.rod(BONE,(x,-1.51,1.94),(x,-1.88,1.94),.267,8,.235)
        bolt.rod(INK,(x,-1.875,1.94),(x,-1.914,1.94),.177,10,cap=LAMP,level=1)
        bolt.rod(INK,(x,-1.91,1.94),(x,-1.93,1.94),.103,8,level=0)
        m.part('GroundMuzzle'+label,bolt,(x,-1.951,1.94))
        recoil(bolt,.194)
    return m

def earthbreaker(m):
    base=m.part('Carriage',m.root,(0,0,1.14))
    base.box(INK,(0,0,1.175),(1.96,2.045,.583),.408)
    base.box(TEAM,(0,0,1.433),(2.078,2.233,.345),.33,bevel=.048)
    base.box(DARK,(0,-1.077,1.208),(1.13,.32,.395),.109,1)
    base.box(LAMP,(0,-1.25,1.24),(.729,.033,.076),.014,1)
    base.rod(STEEL,(0,0,1.566),(0,0,1.75),.956,16)
    yaw,pitch=m.gun(base,'Ground',(0,.019,2.028))
    yaw.rod(INK,(0,0,1.67),(0,0,1.986),.824,12)
    yaw.box(DARK,(0,.3,1.932),(1.839,1.862,.553),.243)
    yaw.box(TEAM,(0,1.041,2.195),(1.66,.541,.434),.102,1)
    yaw.slits(0,1.12,2.418,1.067,3,.097)
    for s,label in [(-1,'L'),(1,'R')]:
        x=s*.773
        yaw.shell(BONE,[(-.92,x,1.994,.30,.48),(-.435,x,2.12,.56,.87),
                        (.637,x,2.137,.552,.842),(1.047,x,2.069,.403,.609)])
        yaw.box(TEAM,(x,.072,2.54),(.46,1.105,.131),.074)
        yaw.slits(x,.345,2.611,.29,4,.113)
        yaw.mark(x,-.251,2.61,.345)
        yaw.hub(x+s*.199,0,2.095,.313,s,1)
        for q,fb in [(-1,'F'),(1,'B')]:
            hip=(s*.917,q*.776,1.318)
            knee=(s*1.54,q*1.623,1.019)
            foot=(s*1.798,q*1.393,.196)
            leg(m,base,s,hip,knee,foot,label+fb,.5 if s==q else 0,.178,True)
            thigh=m.parts['Thigh'+label+fb]
            thigh.rod(BONE,hip,knee,.351,6,.271)
            thigh.box(TEAM,(s*1.464,q*1.523,1.187),(.45,.525,.264),.082,1,yaw=-q*s*31)
            thigh.box(LAMP,(s*1.47,q*1.523,1.324),(.21,.093,.02),level=0,yaw=-q*s*31)
    pitch.box(INK,(0,0,2.09),(1.066,1.449,.747),.155)
    bolt=m.part('RailSlide',pitch,(0,0,2.176))
    bolt.shell(STEEL,[(-1.83,0,2.197,.58,.391),(-.812,0,2.196,.936,.685),
                      (.611,0,2.196,.928,.692),(.897,0,2.18,.631,.457)])
    bolt.box(BONE,(0,-.236,2.526),(.802,1.366,.174),.133)
    bolt.mark(0,-.411,2.618,.62,TEAM)
    bolt.slits(0,.117,2.619,.405)
    bolt.box(INK,(0,-2.473,2.201),(.371,2.747,.244),.051)
    bolt.box(LAMP,(0,-2.696,2.337),(.107,2.043,.046),.017,1)
    for s in [-1,1]:
        x=s*.246
        bolt.shell(TEAM,[(-3.98,x,2.237,.18,.328),(-3.467,x,2.234,.245,.431),
                         (-1.199,x,2.201,.319,.44)])
        bolt.box(BONE,(x,-2.684,2.43),(.19,1.739,.074),.029,1)
        bolt.box(DARK,(x,-3.763,2.245),(.306,.517,.49),.051,1)
        bolt.box(LAMP,(x,-4.03,2.241),(.16,.034,.208),level=1)
        bolt.box(BONE,(x,-3.76,2.491),(.203,.194,.023),level=0)
    m.part('GroundMuzzle',bolt,(0,-4.06,2.224))
    recoil(bolt,.436)
    # Default deployment is elevated. Only the slide is keyed by firing.
    pitch.rest_angle=-12
    scanner=m.part('Rangefinder',base,(0,-1.244,1.228))
    scanner.box(STEEL,(0,-1.249,1.245),(.14,.071,.172))
    scanner.box(LAMP,(0,-1.292,1.246),(.068,.028,.137),level=1)
    waves(scanner,'idle_loop','x',.282)
    waves(scanner,'move_loop','x',.264,0,2)
    return m
