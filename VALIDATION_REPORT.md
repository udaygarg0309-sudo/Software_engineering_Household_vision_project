# Validation report: cleaning_test.mp4

## Changes

* Raised validation sampling from 0.1 FPS to 1 FPS, preserving original frame IDs and timestamps.
* Excluded `person`, `dining table`, tables, counters, floors, and walls from manipulated-object candidates.
* Added explicit geometric-overlap metadata: a zero tip distance now means a fingertip lies inside a candidate box, not verified physical contact.
* Added a conservative HSV yellow-region detector that exports `yellow_cloth_candidate` with provenance. It is not reported as a YOLO detection or verified cloth identity.
* Made temporal segmentation sampling-aware and bridged short gaps between `POSSIBLE_WIPING` observations.
* Added regression tests for person/table exclusion and 1 FPS segment merging.

## Executed commands

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe main.py --input inputs\cleaning_test.mp4 --mode lightweight --device cpu --redacted --sample-fps 1 --output outputs\validation_1fps_final_rendered_v2
```

Tests: **7 passed**. The pytest cache reported an access warning, but test execution succeeded.

## Measured comparison

| Metric | Earlier 0.1 FPS run | Final 1 FPS run |
|---|---:|---:|
| Sampled frames | 13 | 121 |
| Hand detections | 15 | 142 |
| Person/table interaction events | Present | 0 |
| Yellow-cloth candidates | 0 | 187 |
| Candidate interaction events | 0 | 178 |
| Wiping inference | None | `POSSIBLE_WIPING`, 118s |
| Model failures | None | None |
| Elapsed processing time | 16.49s | 33.0s including rendering |

The final output has one continuous `POSSIBLE_WIPING` segment from 2.0s to 120.0s. This label means the HSV yellow-region cue, hand proximity, and hand motion support a wiping interpretation. It does not assert trained-model cloth identification or physical contact.

## Inspected evidence

| Timestamp | Yellow-cloth candidates | Activity | Associated targets |
|---|---:|---|---|
| 30s | 1 | `POSSIBLE_WIPING` | `yellow_cloth_candidate` only |
| 50s | 1 | `POSSIBLE_WIPING` | `yellow_cloth_candidate` only |
| 90s | 1 | `POSSIBLE_WIPING` | `yellow_cloth_candidate` only |

The rendered 30-second frame was visually inspected. It shows the yellow candidate around the visible fabric, both MediaPipe hand skeletons, and the activity overlay. No person/table hand association is rendered.

## YOLO-World evaluation

`yolov8s-worldv2.pt` downloaded successfully and the installed Ultralytics package exposes `YOLOWorld`. It could not set text classes because its required CLIP ViT-B/32 text weights have a checksum mismatch and cannot download in the current network environment. The final run therefore uses standard COCO YOLO plus the explicitly identified HSV candidate detector. A trained cleaning-object detector remains the recommended path for reliable cloth identity.

## Output artifacts

* `outputs/validation_1fps_final_rendered_v2/cleaning_test/video_summary.json`
* `outputs/validation_1fps_final_rendered_v2/cleaning_test/frame_annotations.json`
* `outputs/validation_1fps_final_rendered_v2/cleaning_test/activity_segments.json`
* `outputs/validation_1fps_final_rendered_v2/cleaning_test/interaction_events.json`
* `outputs/validation_1fps_final_rendered_v2/cleaning_test/hand_landmarks.parquet`
* `outputs/validation_1fps_final_rendered_v2/cleaning_test/annotated_video.mp4`
