"""the starts read by eye from the enlarged spectra, against the tool's"""
import json,sys
EYE={"02.07r":"She .05 knows .20 I .40 won't .62 stop .86 till 1.21 I 1.36 find 1.58 her. 1.79 I 2.60 haven't 2.72 given 3.06 up 3.26 on 3.50 her 3.68 yet. 3.82 I 4.85 really 4.98 do 5.34 think 5.70 she 5.90 was 6.14 coerced 6.70 into 7.09 this. 7.32 Someone 7.99 manipulated 8.70 her 9.53 into 9.68 doing 9.99 this. 10.22",
"06.04r":"After .02 she .39 told .63 me .85 how .98 she 1.26 was 1.46 on 1.63 the 1.74 news, 1.86 I 2.37 immediately 2.64 went 3.28 to 3.57 my 3.68 mom 3.86 and 4.16 told 4.48 her 4.68 everything. 4.80",
"06.05r":"She .02 told .18 me .33 that .43 she .55 was .70 being .86 held 1.02 against 1.20 her 1.56 will 1.68 right 1.84 now 2.06 with 2.69 a 2.92 man 3.06 that 3.41 was 3.58 older 3.72 than 3.96 her 4.18 and 4.38 he 4.48 was 4.58 hurting 4.71 her. 5.02 And 5.39 that 5.58 sentence 5.77 absolutely 6.18 grabbed 6.86 me 7.17 in 7.61 every 7.72 way 7.97 as 8.18 a 8.38 mother. 8.46",
"08.01r":"And .04 she .37 told .59 me .79 that .92 she 1.04 was 1.18 going 1.30 to 1.49 give 1.60 me 1.74 a 1.90 call 2.00 once 2.36 he 2.63 was 2.74 out 2.86 of 3.02 the 3.17 home. 3.31 And 4.23 she 4.55 did 4.79 just 4.97 that. 5.27",
"08.02r":"I .02 was .16 on .44 the .66 video .80 chat 1.10 with 1.31 her 1.49 when 1.70 I 1.86 told 2.03 her 2.17 to 2.33 face 2.51 those 2.79 basement 3.06 stairs 3.45 and 3.91 run 4.02 up 4.17 them 4.43 and 4.97 down 5.08 that 5.27 hallway 5.43 and 5.73 grab 5.91 that 6.15 front 6.36 door 6.52 because 6.70 that 6.99 was 7.10 her 7.25 freedom. 7.44",
"08.04r":"I .02 am .18 so .35 proud .87 of 1.50 how 1.63 brave 1.90 she 2.12 was 2.34 to 2.99 trust 3.50 me 3.87 and 4.08 my 4.28 mom 4.47 to 5.15 get 5.28 her 5.40 out 5.53 of 5.71 that 5.86 horrible 6.02 situation. 6.50"}
if __name__=="__main__":
    C=json.load(open(sys.argv[1]))["passages"]; bad=0; al=[]
    for i,s in EYE.items():
        q=s.split(); w=q[::2]; t=[float(v) for v in q[1::2]]; c=C[i]["words"]; assert w==[x[0] for x in c],(i,)
        for a,b in zip(c,t):
            d=a[1]-b; al.append(abs(d))
            if abs(d)>.06: print(i,a[0],"tool",a[1],"eye",b,f"{d:+.2f}")
    al.sort(); print(len(al),"words; median",round(al[len(al)//2],3),"90%",round(al[int(len(al)*.9)],3),"max",round(al[-1],3))
