"""Offline envelope screen only. No I/O to a charger."""
import itertools,math

def r(t,b=3435):
    return 10000*math.exp(b*(1/(t+273.15)-1/298.15))
def bounds(t):
    vals=[u*r(t,3435*k)*tol/1000+err for u,k,tol,err in itertools.product(
        (36.5,39.5),(.99,1.01),(.99,1.01),(-10,10))]
    return min(vals),max(vals)

for t in (5,10,12,15,20,25,30,35,40,43,45,50):
    print('%2d C  %5d ohm   measured TS %.1f..%.1f mV'%(t,round(r(t)),*bounds(t)))
for j in range(-200,651):
    t=j/10
    lo,hi=bounds(t)
    if t<=10 or t>=45:assert hi<245 or lo>530
print('PASS assumed corners vs 245..530 mV hold window. No real charging authorized.')
