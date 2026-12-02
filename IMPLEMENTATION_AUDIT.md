# Implementation audit

## Audited source

* EgoAnnotate: pipeline, hand/caption/segment layers, media probe/frame utilities, parsing/storage/schema, model registry, tests and `pyproject.toml`. Its `segment.py` remains deliberately unimplemented in the original; `activity/temporal_segmentation.py` supplies actual grouping in this project. Its strict redacted-only gate was retained.
* HOI Recognition: stream classes, YOLO loader, hand output, fusion engine, EMA motion analyzer, logger, runner, video ingestion/rendering, configuration, tests, and weights. Its runner's motion block explicitly skips detail; this project executes `MotionAnalyzer.update()` for every frame and feeds it to fusion.
* Sparkonomy: all 23 notebook cells, including 12-category CLIP zero-shot classification, 512-D embeddings, Whisper, EasyOCR, OpenCV, librosa, 28-feature schema/assembly/validation, plus build/dashboard sources and requirements. Its MediaPipe component is face detection and was not used for hands.

## Implemented and dependency-tested

* Pure-Python interaction geometry, EMA, temporal segmentation, annotation validation, exporters and object tracking have automated unit tests.
* Syntax compilation succeeded with the available interpreter.
* The dependency-free geometry, EMA, schema, and temporal-segmentation checks pass in this workspace.

## Follow-up repair (current revision)

* MediaPipe hand initialization now supports both public and supported internal Solutions import paths and exports handedness confidence. It no longer reports an empty hand stream as a working stage.
* Default COCO detections are restricted to household-relevant supported labels, eliminating unrelated COCO output from the activity evidence path.
* `--detector yolo-world` exposes an open-vocabulary route for cleaning tools; `--weights` still accepts custom trained cleaning weights.
* Summaries now include per-stage availability, detector calls/failures, object counts, hand statistics, interactions, elapsed time, and complete segment details.
* Segments now carry duration, interaction state and supporting frame IDs. They intentionally remain `UNKNOWN` when there is no real hand/object/CLIP evidence.

## Windows MediaPipe validation (executed)

The parent `.venv` was inspected directly. It uses CPython 3.12.10 and contains one OpenCV distribution (`opencv-contrib-python==4.11.0.86`), `numpy==1.26.4`, `mediapipe==0.10.21`, `protobuf==4.25.9`, `pyarrow==18.1.0`, `torch==2.15.0+cpu`, and `ultralytics==8.4.225`. The actual cause of the intermittent DLL error was isolated: importing **PyArrow before MediaPipe** reproduces it, while MediaPipe-first followed by PyArrow, Torch, and Ultralytics succeeds. The pipeline and diagnostic therefore load MediaPipe first. A `mp.solutions.hands.Hands` instance processed the first `cleaning_test.mp4` frame and closed cleanly; that frame had zero visible hand detections, which is a valid observed result. The project suite completed with **5 passed** (only a pytest-cache permission warning).

A real CPU end-to-end run on `inputs/cleaning_test.mp4` at 0.1 FPS completed in 11.64 seconds after this repair: 13 frames, 12 frames with YOLO detections, 15 real hand detections across 9 frames, 19 geometric interaction events, a valid 15-row Parquet hand export, and no model failures. The bounded sampling run intentionally used `--no-render`; run at the normal sample rate without that option to create the annotated MP4.

## Implemented but not tested with real weights in this environment

* YOLO/MediaPipe pipeline, MP4 renderer, PyArrow parquet output, CLIP loading, Whisper, EasyOCR, librosa, FFmpeg audio extraction. The current environment has Python 3.10.11 with neither PyYAML nor pytest, while this system requires Python 3.11/3.12 and package installation.

## Requires external weights/service

* `yolov8n.pt` already exists in the HOI checkout; custom cleaning-class YOLO weights are needed for non-COCO objects.
* CLIP/Whisper/EasyOCR download model assets on first use.
* An OpenAI-compatible VLM endpoint/model/key must be configured; the fake caption backend is test-only.
* FFmpeg is required for audio extraction.

## Not implemented

* There is no claim of direct physical contact; all hand-object events are explicitly geometric inferences.
* Provider-specific VLM image transport is intentionally not enabled without a configured model/provider contract.
