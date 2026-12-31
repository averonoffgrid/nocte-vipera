# Called by design.py; all local distances in mm.
def route():
 # input and power
 path('VIN',F,[pt('J1',1),(-17.3,11.9),pt('F1',1)],.5)
 path('VIN_FUSED',F,[pt('F1',2),pt('D1',2)],.5)
 path('VIN_PROT',F,[pt('D1',1),(-2.54,11.76),pt('U3',1)],.55)
 path('VIN_PROT',B,[pt('C1',1),(-13.7,6.8),(-10,6.8),(-10,10),(-6.5,13.5),pt('U3',1)],.55)
 # 3V3 distribution; via drops from top to inner 2
 drops=[('U1',3,(-8.4,-17.5)),('C2',1,(-12.975,-18.7)),('C3',1,(-12.975,-14.5)),('R1',1,(-16,-11.5)),('R2',2,(13.7,-17)),('TP6',1,(14,11.2)),('C7',1,(5.025,11.2)),('FB1',1,(-8.425,1.2))]
 for ref,n,q in drops:
  path('3V3',F,[pt(ref,n),q],.32 if ref=='U1' else .45);via('3V3',q)
 path('3V3',I,[pt('U3',3),(2.54,11.2),(5.025,11.2),(14,11.2)],.65)
 path('3V3',I,[(2.54,11.2),(0,11.2),(-7.5,10.5),(-8.425,1.2),(-14.8,-4),(-14.8,-10),(-12.975,-14.5),(-12.975,-18.7)],.65)
 path('3V3',I,[(-12.975,-14.5),(-16,-11.5)],.45)
 path('3V3',I,[(-12.975,-14.5),(-11.1,-15.0),(-11.1,-17.5),(-8.4,-17.5)],.5)
 path('3V3',I,[(14,11.2),(17.2,8),(17.2,-11),(13.7,-17)],.5)
 # bootstrap EN and UART
 path('BOOT',F,[pt('U1',4),(-8.5,-16.65)],.25);via('BOOT',(-8.5,-16.65))
 path('BOOT',F,[pt('R1',2),(-12.975,-10.1)],.25);via('BOOT',(-12.975,-10.1))
 path('BOOT',F,[pt('TP5',1),(12.3,6)],.25);via('BOOT',(12.3,6))
 path('BOOT',B,[(-8.5,-16.65),(-8.5,-14),(-12.4,-10.1),(-12.975,-10.1),(-10.5,-7.625),(-6,-4.15),(7.7,-4.15),(10,0),(10,3.7),(12.3,6)],.25)
 path('EN',F,[pt('U1',45),(8.8,-19.2),pt('R2',1),pt('C4',1),(10.725,-11.5),(11.3,-10.925),(11.3,2.5),pt('TP4',1)],.25)
 path('UART_TX',F,[pt('U1',39),(8.5,-14.1)],.25);via('UART_TX',(8.5,-14.1))
 path('UART_RX',F,[pt('U1',40),(8.5,-15.15)],.25);via('UART_RX',(8.5,-15.15))
 for net,ref,q in [('UART_TX','TP2',(12.2,-4.5)),('UART_RX','TP3',(15.7,-1))]:
  path(net,F,[pt(ref,1),q],.25);via(net,q)
 path('UART_TX',B,[(8.5,-14.1),(9.5,-13.1),(9.5,-7.2),(12.2,-4.5)],.25)
 path('UART_RX',B,[(8.5,-15.15),(15.5,-15.15),(17,-13.65),(17,-2.3),(15.7,-1)],.25)
 # I2C
 path('SDA',F,[pt('U1',8),(-8.4,-13.25),(-8.4,-6.475),pt('R3',2),(-9.175,-4.25),(-6.2,-4.25),(-4.2,-2.6977),pt('U2',1)],.25)
 path('SCL',F,[pt('U1',9),(-7.65,-12.4)],.25);via('SCL',(-7.65,-12.4))
 path('SCL',F,[pt('R4',2),(-8,-2.8)],.25);via('SCL',(-8,-2.8))
 path('SCL',G,[(-7.65,-12.4),(-7.65,-5.5),(-6.4,-4.0),(-.1849,-4.0),pt('U2',4)],.25)
 path('SCL',G,[(-8,-2.8),(-8,-4),(-6.4,-4)],.25)
 # filtered rail
 path('SENSOR_3V3',F,[pt('R3',1),pt('R4',1),(-10.825,0),(-6.775,0),pt('FB1',2),(-6.775,4.7),pt('C5',1)],.35)
 path('SENSOR_3V3',F,[pt('C5',1),(-4.0,4.125),(-2.55,2.6977),pt('U2',2),(-.1,3.8),pt('C6',1)],.35)
 # GND stitching to continuous ground layers.
 path('GND',F,[pt('U1',62),pt('U1',65)],.35)
 for q in [(-6,-19.3),(-3.4,-19.3),(0,-19.3),(3.4,-19.3),(6,-19.3)]:
  path('GND',F,[(q[0],-20.25),q],.30);via('GND',q)
 for q in [(-.825,-14.075),(.825,-12.425),(-.825,-12.425),(.825,-14.075)]:
  via('GND',q)
 # explicit perimeter ground drops
 for ref,n,q in [('U1',1,(-8.05,-19.2)),('U1',2,(-8.05,-18.35)),('U1',42,(8.05,-16.65)),('U1',43,(8.05,-17.5)),('U1',64,(7,-5.3)),('C2',2,(-10.025,-16.2)),('C3',2,(-10.225,-13.4)),('C4',2,(13.4,-14.5)),('C5',2,(-2.725,8.2)),('C6',2,(2.275,8.2)),('C7',2,(8.0,14.4)),('TP1',1,(15.6,-8))]:
  path('GND',F,[pt(ref,n),q],.25);via('GND',q)
 # planes on all layers, with antenna zone in footprint providing keep-out
 for layer in [F,G,I,B]:
  z=p.ZONE(board);z.SetLayer(layer);z.SetNet(nets['GND']);z.SetLocalClearance(p.FromMM(.22));z.SetMinThickness(p.FromMM(.20));z.SetPadConnection(p.ZONE_CONNECTION_FULL);z.SetThermalReliefGap(p.FromMM(.25));z.SetThermalReliefSpokeWidth(p.FromMM(.3))
  poly=z.Outline();poly.NewOutline()
  for a in points:poly.Append(int(V(*a).x),int(V(*a).y))
  board.Add(z)
 board.BuildConnectivity()
 p.ZONE_FILLER(board).Fill(board.Zones())
 label('NOCTE VIPERA R2.0',(0,20),size=1.0)
 label('12–24V SELV',(-10,18),size=.8)
 for n,t in enumerate(['GND','TX','RX','EN','BOOT','3V3'],1):
  label(t,(17 if n!=3 else 16.8, -8+(n-1)*3.5),size=.8)

route()
