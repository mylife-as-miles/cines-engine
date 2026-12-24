import sys, os
a=sys.argv[sys.argv.index("--")+1:]
sys.argv=[sys.argv[0],"--","night_table","clock_944,clock_944_signal,clock_952_signal,clock_952,clock_1037",a[0],a[1],a[2]]
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"run1.py")).read(),"run1.py","exec"))
