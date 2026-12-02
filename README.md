# Unified Household Video Understanding Pipeline

An executable integration of the local EgoAnnotate, HOI Recognition, and Sparkonomy projects. Original repositories remain untouched. It uses an adapter architecture rather than copying their directories.

## Privacy

EgoAnnotate's contract is preserved: annotation stages accept only a redacted video. Every invocation requires `--redacted` as an explicit confirmation. This flag is not a redaction tool and does not replace human redaction review.

## Install (Windows PowerShell / VS Code)

Use Python 3.12.10 on Windows 11. The tested native combination is NumPy 1.26.4, MediaPipe 0.10.21, protobuf 4.25.9, OpenCV contrib 4.11.0.86, and PyArrow 18.1.0. Do not install `opencv-python` or `opencv-python-headless` alongside `opencv-contrib-python`.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
# Optional: install the CUDA build of Torch appropriate for your system first.
pip install -r requirements.txt
```

`ffmpeg` must be installed and on `PATH` for audio extraction. In VS Code choose `.venv` as the Python interpreter. GPU selection is automatic only after `torch.cuda.is_available()` succeeds; use `--device cpu` to force CPU.

## Run

```powershell
python main.py --input inputs\cleaning_video.mp4 --mode lightweight --redacted
python main.py --input inputs\cleaning_video.mp4 --mode full --redacted --device auto
python main.py --input inputs\ --batch --mode lightweight --redacted --sample-fps 5
```

First validate the active interpreter and execute a real MediaPipe Hands inference on the first frame of `inputs\cleaning_test.mp4`:

```powershell
python diagnose_environment.py
```

Use `--weights C:\path\to\custom-cleaning-yolo.pt` for a trained cleaning-object detector. The bundled `../hoi-recognition-pipeline/yolov8n.pt` is used by default. For zero-shot object vocabulary use YOLO-World (initial download required):

The repository does not commit the local CLIP ViT-B/32 cache because it is approximately 354 MB and exceeds GitHub's 100 MB file limit. The CLIP adapter downloads or uses its normal local cache when `--mode full` is run. The YOLO-World weights are also optional and can be downloaded with Ultralytics; custom weights should be kept outside Git or stored with Git LFS.

```powershell
python main.py --input inputs\cleaning_test.mp4 --mode lightweight --device cpu --detector yolo-world --redacted
```

YOLO-World is a useful open-vocabulary detector, but trained custom weights are generally more reliable for visually similar cleaning tools. It remains an object detector, not proof of an action.

## Outputs

Each input gets an output directory containing validated `frame_annotations.json`, `activity_segments.json`, `interaction_events.json`, `video_summary.json`, `video_features.csv`, `hand_landmarks.parquet` (when PyArrow is installed), `object_detections.csv`, checkpoint data, and `annotated_video.mp4` unless `--no-render` was selected.

## Model limits

COCO YOLO detects `person`, `bottle`, `cup`, `bowl`, `chair`, `dining table`, and `sink`; it does **not** natively identify broom, mop, sponge, cloth, spray bottle, bucket, brush, detergent, dustpan, or vacuum cleaner. Provide custom weights with compatible class names for those.

`lightweight` loads YOLO, MediaPipe, OpenCV and rules. `full` additionally loads CLIP. Whisper/EasyOCR/audio-feature adapters are available as modules but are deliberately not run by default in the frame loop, avoiding concurrent VRAM pressure. Captions expose a test-only fake backend and fail explicitly until a configured compatible provider transport is supplied; no VLM description is fabricated.

## Troubleshooting

If the summary reports a DLL load failure, do not mix OpenCV distributions. In the activated `.venv`, first inspect with `python diagnose_environment.py`. If it reports an OpenCV conflict, remove only the conflicting packages from this venv and reinstall the pinned native stack:

```powershell
python -m pip uninstall -y opencv-python opencv-python-headless opencv-contrib-python mediapipe numpy protobuf
python -m pip install --no-cache-dir -c constraints-windows-py312.txt numpy mediapipe protobuf opencv-contrib-python
python diagnose_environment.py
```

The diagnostic imports the MediaPipe `_framework_bindings` native extension, creates a `Hands` detector, processes an actual decoded video frame, and closes it. A zero-hand result is reported truthfully if the first frame does not contain a visible hand.

On the validated Windows environment, importing **PyArrow before MediaPipe** reproduces the `_framework_bindings` DLL initialization error. This is a native-DLL load-order conflict. The project initializes MediaPipe before PyArrow; do the same in any custom script.

If YOLO reports no custom cleaning objects with the bundled model, that is expected: COCO has no broom/mop/cloth classes. Use trained custom weights or the explicit `--detector yolo-world` invocation above.

## Provenance

* `vision/mediapipe_hands.py` follows EgoAnnotate's MediaPipe hand workflow (21 landmarks, timestamped tracking), retaining its redacted-only constraint.
* `detection/yolo_detector.py`, `interaction/fusion_engine.py`, and `interaction/motion_analyzer.py` adapt HOI's YOLO detection contracts, geometric fusion, temporal state logic, and EMA motion approach.
* `vision/clip_classifier.py`, visual features, audio features, and Whisper wrapper adapt Sparkonomy notebook implementations; CLIP is `openai/clip-vit-base-patch32` and preserves its 512-dimensional image embedding.

See `IMPLEMENTATION_AUDIT.md` for tested status and external requirements.
