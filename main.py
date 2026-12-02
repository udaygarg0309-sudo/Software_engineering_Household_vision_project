from __future__ import annotations
import argparse,json,logging,sys,time
from pathlib import Path
import yaml
from ingestion.video_loader import input_videos
from ingestion.video_metadata import read_metadata
from ingestion.frame_extractor import frames
from detection.yolo_detector import YOLODetector
from detection.object_tracker import ObjectTracker
from detection.color_cloth_detector import YellowClothCandidateDetector
from vision.mediapipe_hands import HandDetector
from vision.clip_classifier import ClipClassifier
from vision.visual_features import complexity,motion,color_variance
from interaction.motion_analyzer import MotionAnalyzer
from interaction.fusion_engine import FusionEngine
from activity.activity_classifier import classify
from activity.temporal_segmentation import segment
from annotation.json_exporter import export_frames,export_json
from annotation.csv_exporter import export_csv
from annotation.parquet_exporter import export_hands
from rendering.video_renderer import Renderer
from rendering.overlays import draw
from storage.checkpoint_manager import Checkpoints

ROOT=Path(__file__).parent
def load(name): return yaml.safe_load((ROOT/'config'/name).read_text())
def run(video,args):
 started=time.perf_counter()
 meta=read_metadata(video); out=Path(args.output)/video.stem;out.mkdir(parents=True,exist_ok=True)
 if args.resume and (out/'video_summary.json').exists():
  return json.loads((out/'video_summary.json').read_text(encoding='utf8'))
 thresholds=load('thresholds.yaml'); prompts=load('activity_categories.yaml')
 object_config=load('object_classes.yaml'); coco_classes=object_config['coco']
 world_prompts=object_config.get('yolo_world_prompts', object_config.get('custom_required', []))
 selected_weights=args.world_weights if args.detector=='yolo-world' else args.weights
 # Initialize MediaPipe before any optional PyArrow import. On Windows 11 this
 # avoids PyArrow's native DLL load order conflicting with MediaPipe bindings.
 hands=HandDetector()
 yolo=YOLODetector(selected_weights,args.device,args.confidence,coco_classes if args.detector=='yolo' else None,args.detector,world_prompts)
 tracker=ObjectTracker(thresholds['tracker_iou']); cloth_detector=YellowClothCandidateDetector(); motion_engine=MotionAnalyzer(thresholds['ema_alpha']); fusion=FusionEngine(thresholds); clip=ClipClassifier(prompts,args.device) if args.mode=='full' else None
 renderer=Renderer(out/'annotated_video.mp4',meta['fps'],meta['width'],meta['height']) if not args.no_render else None; checkpoint=Checkpoints(out/'checkpoint.json'); rows=[]; hand_rows=[]; object_rows=[]; feature_rows=[]; previous=None; failures=[x for x in [yolo.error,hands.error,clip and clip.error] if x]; repeat=max(1,round(meta['fps']/args.sample_fps)) if args.sample_fps else 1
 for fid,ts,frame in frames(video,meta['fps'],args.sample_fps):
  # Resume is safe for model work but annotations are regenerated for a consistent export.
  objects=tracker.update(yolo.detect(frame)+cloth_detector.detect(frame)); detected_hands=hands.detect(frame,fid,ts); mot=motion_engine.update(detected_hands); events=fusion.fuse(detected_hands,objects,mot,frame.shape[0]*frame.shape[1]); clip_result=clip.classify(frame) if clip else None; activity=classify(objects,events,mot,clip_result)
  row={'video_id':video.stem,'frame_id':fid,'timestamp':ts,'objects':objects,'hands':detected_hands,'interactions':events,'activity':activity};rows.append(row)
  for h in detected_hands: hand_rows.append({'video_id':video.stem,'frame_id':fid,'timestamp':ts,**h})
  for o in objects: object_rows.append({'video_id':video.stem,'frame_id':fid,'timestamp':ts,**o})
  feature_rows.append({'video_id':video.stem,'frame_id':fid,'timestamp':ts,'visual_complexity':complexity(frame),'motion_intensity':motion(previous,frame),'color_variance':color_variance(frame),'clip_label':clip_result['label'] if clip_result else 'not_loaded'}) ;previous=frame
  if renderer:
   annotated=draw(frame.copy(),objects,detected_hands,events,activity,ts)
   for _ in range(repeat): renderer.write(annotated)
  checkpoint.save(fid)
 if renderer:renderer.close()
 hands.close()
 segments=segment(rows,args.sample_fps); export_frames(out/'frame_annotations.json',rows);export_json(out/'activity_segments.json',segments);export_json(out/'interaction_events.json',[{'video_id':r['video_id'],'frame_id':r['frame_id'],'timestamp':r['timestamp'],'events':r['interactions']} for r in rows]);export_csv(out/'object_detections.csv',object_rows);export_csv(out/'video_features.csv',feature_rows)
 parquet=export_hands(out/'hand_landmarks.parquet',hand_rows)
 failures += [x for x in [yolo.error,clip and clip.error] if x and x not in failures]
 object_counts={};
 for obj in object_rows: object_counts[obj['class']]=object_counts.get(obj['class'],0)+1
 hand_frames=sum(1 for r in rows if r['hands']); interaction_count=sum(len(r['interactions']) for r in rows); interaction_counts={}; activity_counts={}; activity_durations={}
 for r in rows:
  for event in r['interactions']: interaction_counts[event['object_class']]=interaction_counts.get(event['object_class'],0)+1
 for s in segments:
  activity_counts[s['activity_label']]=activity_counts.get(s['activity_label'],0)+1; activity_durations[s['activity_label']]=round(activity_durations.get(s['activity_label'],0)+s['duration_seconds'],3)
 summary={'video_id':video.stem,'metadata':meta,'mode':args.mode,'detector':args.detector,'sampling_fps':args.sample_fps,'frames_processed':len(rows),'frames_with_objects':sum(1 for r in rows if r['objects']),'objects_detected':object_counts,'unique_tracked_objects':len(tracker.tracks),'hand_detection':{'frames_with_hands':hand_frames,'detections':len(hand_rows),'availability_error':hands.error},'interaction_events':interaction_count,'interaction_counts_by_object_class':interaction_counts,'activity_segments':len(segments),'activity_counts':activity_counts,'activity_durations_seconds':activity_durations,'segments':segments,'stage_status':{'yolo':{'available':yolo.error is None,'calls':yolo.calls,'inference_failures':yolo.failures},'yellow_cloth_heuristic':{'available':True,'provenance':'HSV color segmentation; outputs are candidates, not trained-model detections'},'mediapipe_hands':{'available':hands.error is None},'clip':{'requested':args.mode=='full','available':bool(clip and not clip.error)}},'model_failures':failures,'elapsed_seconds':round(time.perf_counter()-started,2),'outputs':{'parquet_written':parquet,'annotated_video':not args.no_render},'limitations':['COCO weights are restricted to supported household classes. YOLO-World initialization requires its CLIP text weights; use trained custom weights for reliable cloth identity.','Yellow-cloth candidates are HSV color evidence, not a trained object-model detection or verified cloth identity.','Interaction contact is geometric inference, not direct physical-contact proof.']};export_json(out/'video_summary.json',summary);return summary
def main():
 p=argparse.ArgumentParser(description='Unified household video understanding pipeline')
 p.add_argument('--input',required=True);p.add_argument('--output',default='outputs');p.add_argument('--batch',action='store_true');p.add_argument('--mode',choices=['lightweight','full'],default='lightweight');p.add_argument('--device',default='auto');p.add_argument('--sample-fps',type=float,default=5);p.add_argument('--weights',default=str(ROOT.parent/'hoi-recognition-pipeline'/'yolov8n.pt'));p.add_argument('--detector',choices=['yolo','yolo-world'],default='yolo');p.add_argument('--world-weights',default='yolov8s-worldv2.pt',help='YOLO-World weights/model name; downloaded by Ultralytics when needed');p.add_argument('--confidence',type=float,default=.35);p.add_argument('--resume',action='store_true');p.add_argument('--redacted',action='store_true',help='Confirm annotation input is redacted, as required by EgoAnnotate-derived hand/VLM stages.');p.add_argument('--no-render',action='store_true')
 args=p.parse_args()
 if not args.redacted: p.error('Refusing annotation without --redacted. This project preserves EgoAnnotate privacy constraints.')
 logging.basicConfig(level=logging.INFO,format='%(levelname)s %(message)s');reports=[]
 for v in input_videos(args.input,args.batch):
  try: reports.append(run(v,args));print(f'Completed {v}')
  except Exception as e: logging.exception('Failed %s',v);reports.append({'video':str(v),'error':str(e)})
 export_json(Path(args.output)/'run_report.json',reports)
 if any('error' in x for x in reports):sys.exit(1)
if __name__=='__main__':main()
