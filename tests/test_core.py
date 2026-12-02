from interaction.motion_analyzer import MotionAnalyzer
from interaction.geometric_heuristics import assess
from activity.temporal_segmentation import segment
from annotation.annotation_schema import validate_frame
from interaction.fusion_engine import FusionEngine
def test_ema():
 m=MotionAnalyzer(alpha=.5);h={'hand_id':'right','wrist':[0,0]};m.update([h]);h['wrist']=[10,0];assert m.update([h])['right']['speed']==5
def test_geometry_touch():
 h={'fingertips':[[5,5]],'wrist':[0,0],'bbox':[0,0,10,10]};o={'bbox':[1,1,9,9]};assert assess(h,o,{'touch_px':2,'near_px':10})['state']=='TOUCHING'
def test_segment():
 rows=[{'frame_id':0,'timestamp':0,'objects':[],'interactions':[],'activity':{'label':'UNKNOWN','confidence':0,'description':'x'}},{'frame_id':1,'timestamp':.1,'objects':[],'interactions':[],'activity':{'label':'UNKNOWN','confidence':0,'description':'x'}}];assert len(segment(rows))==1
def test_schema():
 assert validate_frame({'video_id':'x','frame_id':0,'timestamp':0.,'objects':[],'hands':[],'interactions':[],'activity':{}})['video_id']=='x'
def test_person_and_table_are_not_manipulation_targets():
 hand={'hand_id':'right','wrist':[10,10],'fingertips':[[10,10]],'bbox':[0,0,20,20]}
 objects=[{'track_id':1,'class':'person','bbox':[0,0,100,100]},{'track_id':2,'class':'dining table','bbox':[0,0,100,100]}]
 engine=FusionEngine({'touch_px':20,'near_px':80,'excluded_manipulation_classes':['person','dining table'],'max_manipulation_area_fraction':.35})
 assert engine.fuse([hand],objects,{'right':{'state':'ACTIVE'}},10000)==[]
def test_segment_merges_one_fps_unknown_observations():
 rows=[{'frame_id':0,'timestamp':0.,'objects':[],'interactions':[],'activity':{'label':'UNKNOWN','confidence':0,'description':'x'}},{'frame_id':30,'timestamp':1.,'objects':[],'interactions':[],'activity':{'label':'UNKNOWN','confidence':0,'description':'x'}}]
 result=segment(rows,sample_fps=1)
 assert len(result)==1 and result[0]['duration_seconds']==1.
