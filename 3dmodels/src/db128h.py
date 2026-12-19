# Clean DB128H-5.08-xP model. KiCad 3D coords: pin 1 at origin, board at z=0, wire side towards -Y (footprint +y).
import sys, cadquery as cq
P=5.08
def make(n):
    w=(n-1)*P; x0,x1=-2.54,w+2.54
    base=cq.Workplane().box(x1-x0,12.6,13,centered=False).translate((x0,-11,0)).edges('|X and <Y and >Z').chamfer(1.2)
    tower=(cq.Workplane('YZ').polyline([(-6,13),(1.6,13),(1.6,19),(0.2,25.3),(-5,25.3),(-6,18)]).close()
           .extrude(x1-x0).translate((x0,0,0)))
    body=base.union(tower)
    metal=None
    for i in range(n):
        x=i*P
        body=body.cut(cq.Workplane('XZ').center(x,6.8).rect(3.8,3.8).extrude(7).translate((0,-11,0)))       # wire entry
        body=body.cut(cq.Workplane().center(x,-2.4).circle(1.9).extrude(3).translate((0,0,22.6)))          # screw well
        if i: body=body.cut(cq.Workplane().box(0.5,8,6).translate((x-P/2,-2.2,24)))                       # pole groove
        head=(cq.Workplane().center(x,-2.4).circle(1.6).extrude(1.2).translate((0,0,23.3))
              .cut(cq.Workplane().box(3.4,0.6,0.6).translate((x,-2.4,24.5)))
              .rotate((x,-2.4,0),(x,-2.4,1),35))
        clamp=cq.Workplane().box(3.4,0.4,3.4).translate((x,-10.6,6.8)).cut(cq.Workplane().box(3,1,3).translate((x,-10.6,6.8)))
        pin=cq.Workplane().box(1.0,1.0,3.6).translate((x,0,-1.8))
        for part in (head,clamp,pin): metal=part if metal is None else metal.union(part)
    a=cq.Assembly()
    a.add(body,name='body',color=cq.Color(0.10,0.10,0.11))
    a.add(metal,name='metal',color=cq.Color(0.78,0.78,0.80))
    return a
for n in (2,3):
    make(n).save(f'{sys.argv[1]}/DB128H-5.08-{n}P_KiCad.step')
print('ok')
