import json,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import stage
m=json.loads(os.environ['ART_JOB'])['model']
exec(compile(open(m).read(),m,'exec'),{'__name__':'model','__file__':m})
