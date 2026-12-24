from metrics import *
M=len(s)
frames=np.arange(M,dtype=int)
# Frame numbers refer to the original edit, zero based. Segment boundaries here preserve source timing.
cuts={0,144,242,246,264,316,318,324,327,330,358,361,374,376,420,540,570,684,726,732,804,1081,1129,1155,1158,1285,1321,1441,1580,1660,1667,1671,1744,1804,1907,1938,1940,2033,2162,2175,2205,2223,2231,2247,2297,2299,2319,2371,2391,2426,2432,2437,2457,2459,2469,2488,2489,2500,2519,2521,2526,2528,2535,2538,2559,2596,2597,2607,2652,2691,2723,2781,2859,2865,2894,2908,2911,2913,2963,2967,2979,3040,3049,3079,3081,3082,3089,3091,3129,3144,3146,M}
special=set()
timed={}
def place(f,*vs):
 for t,v in enumerate(vs,f):timed[t]=v
place(326,326,330,327,330)
place(358,357,361,358)
place(451,450,452,454,454,455)
place(1155,1154,1157,1158)
place(1667,1666,1671,1669,1671)
place(2457,2456)
place(2469,2468,2471)
place(2490,2491)
for a,b in [(2542,2543),(2554,2555),(2562,2561),(2566,2565),(2571,2572),(2574,2575),(2578,2577),(2582,2581),(2586,2585),(2590,2589),(2666,2667),(2674,2675)]:place(a,b)
place(2720,2720,2721,2723,2725,2727,2727,2728,2728)
place(2911,2910,2914,2914,2914,2915,2916,2916,2918,2926,2926,2928,2928,2930,2930,2930,2932,2932,2932,2933,2934,2934,2935,2935,2936,2936,2936)
place(3079,3078,3084,3081,3082,3082,3083,3085,3085,3087,3087,3089,3091,3092)
for a,b in [(3142,3141),(3145,3144),(3146,3147),(3150,3151),(3154,3155),(3157,3156),(3158,3159),(3162,3163)]:place(a,b)
for a,b in [(314,377),(680,689),(721,760),(1152,1168),(1656,1708),(2174,2185),(2247,2373),(2391,2496),(2496,2607),(2607,2731),(2770,2818),(2859,2980),(3075,3100),(3138,3168)]:
 special.update(range(a,b+1))
special.update(timed)
# Prioritize new motion keys and preserve all action drawings. Hold on the cleanest neighboring line in low-velocity zones. Never sample across a cut.
vel=s.v85.values
mad=s['mad'].values
area=s.area.values
strength=s.grad.values
ink=s.ink.values
def stop(ii):return ii in cuts or ii in special or mad[ii]>4.8 or vel[ii]>=12 or area[ii]>10
i=0
while i<M:
 j=i+1
 if i not in special:
  slow=(vel[i]<3 and area[i]<1.8 and mad[i]<.65)
  if j<M and not stop(j):
   j+=1
   if j<M and slow and not stop(j) and max(area[i+1:j+1])<1.4 and max(mad[i+1:j+1])<.62 and max(vel[i+1:j+1])<=4:j+=1
  # Never hold over a new acting key when the middle drawing is already a narrow exposure.
  if j-i==3 and mad[i+1]<.08 and mad[i+2]>.13:j-=1
  if j-i>=2 and mad[i+1]>.12 and mad[i]>.12 and mad[i+1]>.5*mad[i] and i+2<M and mad[i+2]<.05:j=i+1
 if j>i+1:
  peak=i+int(np.argmax(strength[i:j]))
  # Use a later key only for a measurable reduction in softness.
  if strength[peak]<strength[i]*1.048 or i in cuts:peak=i
  frames[i:j]=peak
 i=j
for i in range(3138,3160):timed[i]=i
for i,j in timed.items():frames[i]=j
np.savetxt('work/order.txt',frames,fmt='%d')
if __name__=='__main__':
 print(len(frames),sum(frames!=np.arange(M)),'choices',len(timed),'specific')
 print(pd.Series(np.diff(np.r_[0,np.where(np.diff(frames)!=0)[0]+1,M])).value_counts().to_dict())
