"""Tracked anti-aircraft, dual-role skimmer and attack drone."""
from forge import *

def launcher(m,parent,x,y,z,s,label,small=False):
    # A moving rack behind a fixed trunnion. Positive Y is recoil.
    rack=m.part('MissileRack'+label,parent,(x,y,z))
    f=.69 if small else 1
    def at(a,b,c): return (x+a*f,y+b*f,z+c*f)
    rack.box(TEAM,at(0,0,0),(.865*f,1.462*f,.727*f),.12*f,bevel=.049*f)
    rack.box(INK,at(0,-.71,0),(.804*f,.186*f,.643*f),.047*f)
    rack.box(BONE,at(0,.33,.02),(.915*f,.65*f,.757*f),.095*f)
    rack.box(DARK,at(0,.715,.0),(.76*f,.173*f,.623*f),.069*f,1)
    rack.mark(x,y+.32*f,z+.403*f,.51*f,TEAM)
    rack.box(BONE,at(s*.419,-.432,0),(.05*f,.105*f,.562*f),level=1)
    if not small:
        rack.slits(x,y-.285,z+.365,.475,3,.113)
        rack.hub(x+s*.446,y+.283,z,.225,s,1)
    for a in [-1,1]:
        for b in [-1,1]:
            rack.rod(STEEL,at(a*.185,-.79,b*.15),at(a*.185,-.845,b*.15),.133*f,8,level=1)
            rack.rod(INK,at(a*.185,-.846,b*.15),at(a*.185,-.865,b*.15),.103*f,8,level=0)
            rack.rod(LAMP,at(a*.185,-.848,b*.15),at(a*.185,-.913,b*.15),.073*f,6,.036*f,level=1)
    m.part('AirMuzzle'+label,rack,at(.185*s,-.936,.15))
    delay=.38 if s==1 else 0
    rack.motion('fire_air','y',[(0,0)]+([(delay,0)] if delay else [])+
                [(delay+.08,.181*f),(delay+.16,.142*f),(delay+.36,.033*f),(1,0)])

def skyguard(m):
    car=m.part('Tracks',m.root,(0,0,.47))
    car.shell(DARK,[(-1.33,0,.614,1.51,.306),(-.864,0,.651,1.878,.706),
                    (1.041,0,.662,1.89,.673),(1.3,0,.61,1.579,.423)])
    car.shell(TEAM,[(-1.388,0,.71,1.246,.253),(-.736,0,.904,1.489,.374),
                    (.47,0,.955,1.529,.277)])
    car.box(INK,(0,-1.384,.681),(.813,.073,.14),level=1)
    car.box(LAMP,(0,-1.425,.697),(.611,.033,.047),level=1)
    car.rod(INK,(0,0,.992),(0,0,1.223),.706,12)
    car.rod(STEEL,(0,0,1.106),(0,0,1.17),.758,12,level=1)
    yaw,pitch=m.gun(car,'Air',(0,0,1.962))
    yaw.box(DARK,(0,.068,1.482),(1.45,1.202,.677),.196)
    yaw.shell(BONE,[(-.781,0,1.438,.61,.353),(-.399,0,1.641,1.042,.744),
                    (.554,0,1.623,1.026,.649)],.18)
    yaw.box(TEAM,(0,-.115,2.016),(.782,.592,.138),.101,1)
    yaw.mark(0,-.177,2.092,.495)
    yaw.box(INK,(0,-.77,1.482),(.515,.064,.177),level=1)
    yaw.box(LAMP,(0,-.81,1.48),(.335,.036,.083),level=1)
    pitch.rest_angle=-35
    pitch.rod(STEEL,(-1.1,0,1.94),(1.1,0,1.94),.226)
    car.box(BONE,(0,-1.043,.995),(.587,.318,.052),.04,1,tilt=18)
    car.box(INK,(0,-1.05,1.024),(.356,.14,.031),level=0,tilt=18)
    for s,label in [(-1,'L'),(1,'R')]:
        x=s*1.032
        # Six independently spinning road wheels sit inside fixed track guards.
        car.shell(INK,[(-1.405,x,.456,.578,.215),(-1.014,x,.4,.658,.799),
                       (1.026,x,.4,.658,.799),(1.393,x,.468,.596,.206)],.11)
        car.box(BONE,(x,0,.858),(.753,2.795,.311),.14,bevel=.042)
        car.box(TEAM,(x,-.867,.967),(.80,.722,.186),.088)
        car.box(TEAM,(x,1.078,.917),(.781,.28,.267),.069,1)
        car.box(LAMP,(x,-1.402,.842),(.388,.033,.097),level=1)
        car.slits(x,.581,1.021,.439,4,.116)
        for i,y in enumerate([-.742,0,.742]):
            r=m.part('Roller'+label+str(i),car,(s*1.368,y,.374))
            r.rod(STEEL,(s*1.31,y,.373),(s*1.391,y,.373),.292,10)
            r.rod(DARK,(s*1.39,y,.373),(s*1.411,y,.373),.233,10,level=1)
            r.rod(TEAM,(s*1.41,y,.373),(s*1.426,y,.373),.142,8,level=0)
            r.box(BONE,(s*1.436,y,.518),(.036,.058,.186),level=1)
            r.motion('move_loop','rx',[(k/12,-360*k/12) for k in range(13)])
        for j in range(10):
            car.box(STEEL,(x,(j-4.5)*.204,.057),(.733,.093,.112),level=0)
        for q in [-1,1]:
            for j in range(3):
                car.box(STEEL,(x,q*(1.083+j*.128),.064+.116*j),(.691,.091,.067),level=0,tilt=q*42)
        launcher(m,pitch,x,0,1.962,s,label)
        for k in range(2):
            car.box(BONE,(x,-1.058+.121*k,1.066),(.49,.063,.016),level=0,yaw=s*11)
    yaw.rod(INK,(0,.551,1.68),(0,.551,2.608),.118)
    yaw.rod(TEAM,(0,.551,1.986),(0,.551,2.35),.158,level=1)
    yaw.rod(INK,(0,.551,2.407),(0,.551,2.932),.112)
    radar=m.part('Radar',yaw,(0,.551,2.923))
    radar.box(DARK,(0,.551,2.956),(1.30,.243,.388),.093)
    radar.box(TEAM,(0,.412,2.96),(1.101,.075,.29),.027,1)
    radar.box(LAMP,(0,.366,2.958),(.936,.038,.055),level=1)
    for s in [-1,1]:
        radar.box(BONE,(s*.614,.518,3.003),(.173,.324,.436),.046,1)
    for clip in ['idle_loop','move_loop']:
        radar.motion(clip,'rz',[(i/16,i*22.5) for i in range(17)])
    return m

def gemini(m):
    frame=m.part('Skimmer',m.root,(0,0,.621))
    frame.shell(INK,[(-1.59,0,.659,.463,.303),(-.688,0,.664,1.42,.604),
                     (.801,0,.711,1.629,.733),(1.463,0,.721,1.166,.465)])
    frame.shell(BONE,[(-1.615,0,.755,.491,.205),(-.901,0,.753,1.038,.419),
                      (.574,0,.856,1.588,.534),(1.219,0,.939,1.261,.278)])
    frame.box(TEAM,(0,-1.432,.859),(.51,.492,.158),.064,1,tilt=9)
    frame.box(LAMP,(0,-1.612,.734),(.332,.07,.073),level=1)
    for s in [-1,1]:
        # Scimitar outriggers, tapering from broad magnetic pads to a split bow.
        x=s*1.067
        frame.box(STEEL,(x*.704,-.111,.622),(.825,1.512,.355),.163)
        frame.shell(DARK,[(-1.996,s*.885,.433,.216,.216),(-1.107,x,.444,.714,.539),
                          (.941,x,.451,.883,.564),(1.55,s*1.141,.608,.555,.436)])
        frame.shell(TEAM,[(-2.055,s*.885,.58,.162,.215),(-1.062,x,.686,.74,.453),
                          (.141,x,.713,.804,.491),(.938,x,.767,.698,.409)],.23)
        frame.shell(BONE,[(-1.299,x,.781,.657,.299),(-1.122,x,.791,.781,.313),
                          (-.883,x,.811,.779,.30)],level=1)
        frame.shell(BONE,[(.069,x,.799,.858,.473),(.491,x,.887,.876,.527),
                          (1.314,x*1.087,.92,.613,.514)],.24)
        frame.box(TEAM,(s*1.121,.85,1.133),(.409,.782,.142),.086,1,tilt=2)
        frame.slits(s*1.133,.885,1.217,.276,4,.102)
        frame.box(LAMP,(s*1.445,-.496,.607),(.065,.88,.088),.015,1,yaw=-s*2)
        for y in [-.722,.693]:
            frame.rod(INK,(x,y,.444),(x,y,.157),.382,10,.343)
            frame.rod(STEEL,(x,y,.212),(x,y,.139),.362,10,level=1)
            frame.rod(LAMP,(x,y,.142),(x,y,.091),.286,10,level=1)
        frame.rod(STEEL,(x,1.283,.741),(x,1.659,.763),.238,10,level=1,cap=LAMP)
        frame.plate(TEAM,[(s*1.217,.48),(s*1.69,1.504),(s*1.62,1.812),(s*1.09,1.026)],
                    .686,.227,1,.19)
    frame.rod(DARK,(0,-.566,.86),(0,-.566,1.186),.584,12)
    yaw,pitch=m.gun(frame,'Ground',(0,-.552,1.361))
    yaw.box(TEAM,(0,-.531,1.293),(1.029,.993,.493),.159)
    yaw.box(BONE,(0,-.398,1.502),(.916,.607,.165),.131,1)
    yaw.mark(0,-.324,1.591,.57,TEAM)
    for s in [-1,1]:
        yaw.hub(s*.437,-.581,1.334,.239,s,1)
    pitch.box(DARK,(0,-.949,1.37),(.656,.888,.436),.079)
    bolt=m.part('PulseSlide',pitch,(0,-1.116,1.373))
    bolt.rod(INK,(0,-1.151,1.375),(0,-2.418,1.375),.161,10)
    bolt.rod(TEAM,(0,-1.361,1.375),(0,-1.791,1.375),.218,8,level=1)
    bolt.rod(BONE,(0,-2.009,1.375),(0,-2.552,1.375),.225,8,.181)
    bolt.rod(INK,(0,-2.543,1.375),(0,-2.595,1.375),.136,8,cap=LAMP,level=1)
    for j in range(3):
        bolt.rod(LAMP,(0,-1.41-.126*j,1.375),(0,-1.451-.126*j,1.375),.226,8,level=0)
    m.part('GroundMuzzle',bolt,(0,-2.609,1.375))
    recoil(bolt,.223)
    frame.rod(INK,(0,.731,1.027),(0,.731,1.65),.461,10,.325)
    frame.rod(LAMP,(0,.731,1.408),(0,.731,1.471),.39,10,level=1)
    ay,ap=m.gun(frame,'Air',(0,.73,1.976))
    ay.box(BONE,(0,.729,1.907),(.707,.822,.701),.151)
    ay.box(INK,(0,.297,2.015),(.436,.13,.21),.021,1)
    ay.box(LAMP,(0,.221,2.021),(.306,.047,.071),level=1)
    ay.slits(0,.724,2.265,.32)
    ap.rod(DARK,(-.676,.73,1.976),(.676,.73,1.976),.159)
    ap.rest_angle=-43
    for s,label in [(-1,'L'),(1,'R')]:
        launcher(m,ap,s*.706,.73,1.976,s,label,True)
    waves(frame,'idle_loop','z',.068)
    waves(frame,'move_loop','rz',3)
    waves(frame,'move_loop','z',.035,0,2)
    sensor=m.part('Scanner',ay,(0,.73,2.273))
    sensor.box(TEAM,(0,.756,2.322),(.547,.319,.135),.044,1)
    sensor.box(LAMP,(0,.589,2.328),(.346,.031,.048),level=1)
    waves(sensor,'idle_loop','rz',24)
    return m

def falcon(m):
    # Flight altitude belongs to the simulation. Root is the keel datum.
    frame=m.part('Fuselage',m.root,(0,0,.65))
    frame.shell(INK,[(-2.139,0,.633,.155,.189),(-.723,0,.685,.886,.622),
                     (.358,0,.708,1.117,.594),(1.434,0,.727,.536,.298)])
    frame.shell(BONE,[(-2.211,0,.728,.142,.125),(-.851,0,.838,.809,.407),
                      (.296,0,.818,1.078,.424),(1.241,0,.835,.545,.275)])
    frame.shell(TEAM,[(-1.886,0,.786,.205,.101),(-.744,0,1.023,.654,.316),
                      (.156,0,.967,.696,.312),(.651,0,.963,.478,.161)])
    frame.shell(INK,[(-1.613,0,.909,.119,.073),(-.819,0,1.147,.442,.211),
                     (-.53,0,1.12,.337,.116)],level=1)
    frame.box(LAMP,(0,-1.115,1.141),(.085,.502,.034),level=1,tilt=18)
    frame.mark(0,-.137,1.157,.428)
    frame.slits(0,.625,1.05,.361,4,.104)
    for s,label in [(-1,'L'),(1,'R')]:
        def wing(mat,pts,z,h,level=2,inset=0):
            frame.plate(mat,[(s*x,y) for x,y in pts],z,h,level,inset)
        wing(DARK,[(.23,-.969),(2.914,1.038),(2.747,1.473),(.448,.687)],.545,.167)
        wing(BONE,[(.291,-1.041),(2.882,1.061),(2.553,1.226),(.401,.367)],.672,.18,2,.09)
        wing(TEAM,[(.446,-.661),(2.312,.88),(1.681,.797),(.41,-.019)],.839,.056,1)
        wing(TEAM,[(1.783,.248),(2.97,.986),(2.883,1.549),(2.218,1.246)],.59,.251,2,.103)
        wing(INK,[(1.604,.951),(2.767,1.317),(2.491,1.636),(1.442,1.375)],.574,.098,1)
        wing(BONE,[(2.341,.637),(2.554,.769),(2.438,1.311),(2.247,1.213)],.837,.037,1)
        wing(LAMP,[(2.792,1.024),(2.922,1.115),(2.862,1.411),(2.747,1.325)],.842,.037,1)
        x=s*1.016
        frame.shell(DARK,[(-.701,x,.768,.459,.395),(-.279,x,.79,.829,.757),
                          (.807,x,.795,.921,.741),(1.503,x,.801,.647,.611)])
        frame.shell(TEAM,[(-.583,x,.89,.532,.363),(-.276,x,.95,.79,.525),
                          (.961,x,.939,.859,.545),(1.339,x,.914,.694,.386)],.29)
        frame.box(BONE,(x,.527,1.186),(.691,.723,.167),.143,bevel=.041)
        frame.slits(x,.532,1.276,.459,4,.119)
        frame.rod(INK,(x,-.507,.766),(x,-.761,.766),.304,12)
        frame.rod(STEEL,(x,-.759,.766),(x,-.823,.766),.269,12,level=1)
        fan=m.part('Turbine'+label,frame,(x,-.839,.766))
        fan.rod(INK,(x,-.82,.766),(x,-.842,.766),.222,12,level=1)
        for j in range(6):
            t=j*pi/3
            fan.rod(STEEL,(x,-.852,.766),(x+.19*cos(t),-.852,.766+.19*sin(t)),.029,4,level=0)
        fan.rod(LAMP,(x,-.836,.766),(x,-.91,.766),.092,8,.045)
        for clip,count in [('idle_loop',1),('move_loop',4)]:
            fan.motion(clip,'ry',[(j/48,360*count*j*s/48) for j in range(49)])
        frame.rod(INK,(x,1.323,.818),(x,1.71,.818),.372,12,.314)
        frame.rod(LAMP,(x,1.572,.818),(x,1.793,.818),.278,10,.239,1)
        frame.rod(STEEL,(x,1.446,.818),(x,1.543,.818),.362,10,level=1)
        frame.shell(BONE,[(.716,s*.767,1.091,.181,.203),(1.361,s*.81,1.421,.156,.974),
                          (1.741,s*.865,1.612,.092,.445)],.14)
        frame.box(TEAM,(s*.836,1.43,1.803),(.204,.492,.143),.026,1,tilt=8)
        frame.box(LAMP,(s*.836,1.498,1.891),(.104,.137,.038),level=0,tilt=8)
        frame.rod(STEEL,(s*1.791,.848,.566),(s*1.791,.026,.566),.133,8,level=1)
        frame.rod(BONE,(s*1.791,.298,.566),(s*1.791,-.21,.566),.141,8,.042,1)
    yaw,pitch=m.gun(frame,'Ground',(0,-.852,.366))
    yaw.box(DARK,(0,-.77,.389),(.61,.682,.353),.138)
    for s in [-1,1]: yaw.hub(s*.221,-.854,.374,.162,s,1)
    pitch.rest_angle=13
    bolt=m.part('ChinSlide',pitch,(0,-.937,.354))
    bolt.box(TEAM,(0,-1.074,.371),(.461,.717,.261),.095)
    for s,label in [(-1,'L'),(1,'R')]:
        bolt.rod(INK,(s*.131,-1.307,.353),(s*.131,-1.962,.353),.103,8,cap=LAMP)
        bolt.rod(STEEL,(s*.131,-1.72,.353),(s*.131,-1.875,.353),.126,8,level=1)
        m.part('GroundMuzzle'+label,bolt,(s*.131,-1.991,.353))
    recoil(bolt,.152)
    waves(frame,'idle_loop','z',.065)
    waves(frame,'idle_loop','ry',2)
    waves(frame,'move_loop','ry',7)
    waves(frame,'move_loop','z',.053,0,2)
    return m
