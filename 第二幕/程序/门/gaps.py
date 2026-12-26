# door opening in hundredths of a unit at frame t of the act (0 = 0:16:00): one move on every drum hit
cl=lambda x:min(1.,max(0.,x)); out=lambda x,n=2.2:1-(1-cl(x))**n; inn=lambda x,n=2.1:cl(x)**n
HALL=[(192,900,900),(192,900,800,8),(216,800,682,6),(232,682,560,5)]
CLOSE=[(240,700,700),(252,700,655,4),(264,655,615,4),(272,615,575,4),(280,575,545,3)]
def gap_hall(t):
    g=900.
    for s in HALL[1:]:
        if t>=s[0]: g=s[1]+(s[2]-s[1])*out((t-s[0]+1)/s[3])
    return g
def gap_close(t):
    if t>=288: return 0.
    g=700.
    for s in CLOSE[1:]:
        if t>=s[0]: g=s[1]+(s[2]-s[1])*out((t-s[0]+1)/s[3])
    if t>=283: g=545*(1-inn((t-282.5)/5.5))
    return g
push=lambda t:max(0.,(t-192)/48*1.8)
