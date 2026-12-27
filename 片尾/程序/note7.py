# the annotated version of the ending: python3 note7.py frames out part/parts
import sys,os; DE=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path[:0]=[DE,DE+'../../第四幕/程序',DE+'../../第三幕/程序']
from note6 import *; from shots7 import SH,MUS; main(SH,MUS,1872,('第四幕',8),456,tail(R+'第四幕/第四幕_成片.mp4',624),*sys.argv[1:4])
