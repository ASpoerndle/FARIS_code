# x=L1 cos theta1 + L2 cos(theta1+theta2) + L3 cos(theta 1 2 3)
#y = L1 sin theta 1 + L2 sin(theta 1 + 2) + L3 sin (theta 1 2 3)
#phi = theta 1 2 3
import numpy as np

L1 = .08
L2 = .312
L3 = .312
L4 = .01
L5= .01
def findFK(theta_l):
    t1,t2,t3 = theta_l
    x = L2 * np.cos(t1) + L3 * np.cos(t1+t2) + L4 * np.cos(t1+t2+t3)
    y = L2 * np.sin(t1) + L3 * np.sin(t1 + t2) + L4 * np.sin(t1 + t2 + t3)
    phi = t1+t2+t3
    return (x,y), phi
theta_l = [90,116,60,-42,0]
(x,y),phi = findFK(theta_l[1:4])
print((x,y),phi)