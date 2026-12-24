import pandas as pd,numpy as np
s=pd.read_csv("stats.csv")
if __name__=='__main__':
 print(s.describe(percentiles=[.1,.25,.5,.75,.9,.99]).round(2).T)
 for k,v in s[(s.cost>12)&((s.cost>s.cost.rolling(7,center=True).median()*1.7)|(s.cost>20)) | (s.sat<2)].iterrows():print('%4d %6.2f %2d %2d %2d %2d %2d'%(k,k/24,v['mad'],v.cost,v.edg,v.bright,v.sat))
