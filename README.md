# Unified Household Video Understanding Pipeline

An integrated computer vision pipeline for analysing egocentric household videos, detecting objects and hand movements, identifying human-object interactions, and inferring household activities over time.

The project brings together adapted components and workflows from **EgoAnnotate, HOI Recognition, and Sparkonomy** through a unified adapter-based architecture. The original source projects remain separate.

## Key Features

- **Hand tracking:** MediaPipe Hands with 21 hand landmarks and timestamped observations.
- **Object detection:** YOLO-based object detection with support for custom weights and optional YOLO-World.
- **Hand-object association:** Geometric and temporal reasoning to associate hands with plausible manipulated objects.
- **Motion analysis:** Motion features and temporal observations for identifying repeated movements.
- **Activity recognition:** Rule-based activity classification with confidence and unknown-state handling.
- **Temporal segmentation:** Groups compatible activity observations into continuous time intervals.
- **Visual feature extraction:** CLIP-based image embeddings and visual feature extraction in full mode.
- **Annotated video:** Exports visual overlays containing detections, hand landmarks, and activity predictions.
- **Structured outputs:** JSON, CSV, and Parquet exports for downstream analysis.
  
## CLIP Model Weights – Manual Download

The project uses the pretrained **CLIP ViT-B/32** model for visual feature extraction.

The model checkpoint (`ViT-B-32.pt`, approximately 354 MB) is not included in this repository due to GitHub's individual file-size restrictions. It must be downloaded separately.

### Download

[Download ViT-B-32.pt from Hugging Face](https://huggingface.co/Tevior/KV-Control/resolve/main/clip/ViT-B-32.pt)

### Installation

1. Download `ViT-B-32.pt`.
2. Create the following directory in the project root:

   ```text
   weights/clip/
   ```

3. Place the downloaded checkpoint inside it.

The final directory structure should be:

```text
Unified_Household_Pipeline/
└── weights/
    └── clip/
        └── ViT-B-32.pt
```

### Verify the Checkpoint

Run the following PowerShell command:

```powershell
Get-FileHash "weights/clip/ViT-B-32.pt" -Algorithm SHA256
```

Expected SHA-256:

```text
40d365715913c9da98579312b702a82c18be219cc2a73407c4526f58eba950af
```

**Note:** CLIP-based visual feature extraction requires this checkpoint. Without it, CLIP functionality may remain unavailable, although other pipeline components can operate independently.

Only use the checkpoint if its source and integrity have been verified.
## System Architecture

The pipeline is organised into modular stages:

1. **Video input and preprocessing** – reads video metadata, decodes frames, and samples frames at the configured FPS.
2. **Hand detection** – extracts hand landmarks using MediaPipe.
3. **Object detection** – identifies visible objects using YOLO or an optional alternative detector.
4. **Interaction fusion** – combines hand landmarks, object detections, and geometric evidence.
5. **Motion analysis** – analyses movement patterns and temporal changes.
6. **Activity classification** – estimates activities using available object, hand, and motion evidence.
7. **Temporal segmentation** – merges compatible observations into activity intervals.
8. **Rendering and export** – generates annotated video and structured output files.

## Technology Stack

| Area | Technology |
|---|---|
| Language | Python 3.12 |
| Hand tracking | MediaPipe |
| Object detection | Ultralytics YOLO |
| Open-vocabulary detection | YOLO-World (optional) |
| Visual embeddings | OpenAI CLIP |
| Video processing | OpenCV |
| Numerical processing | NumPy |
| Data processing | Pandas |
| Structured storage | PyArrow / Parquet |
| Testing | Pytest |

## Project Structure

```text
Unified_Household_Pipeline/
├── activity/          # Activity classification and temporal segmentation
├── config/            # Pipeline configuration and thresholds
├── detection/         # Object and cleaning-object detection
├── interaction/       # Hand-object fusion and interaction reasoning
├── rendering/         # Annotation overlays and video rendering
├── vision/            # Hand tracking and visual feature extraction
├── tests/             # Unit and regression tests
├── inputs/            # Local input videos
├── outputs/            # Generated pipeline results
├── weights/            # Optional model weights and local model assets
├── main.py             # Main command-line entry point
├── core.py             # Pipeline orchestration
├── diagnose_environment.py
├── requirements.txt
├── constraints-windows-py312.txt
├── pyproject.toml
├── IMPLEMENTATION_AUDIT.md
├── VALIDATION_REPORT.md
└── README.md
```

The exact optional folders and assets depend on the local installation. Generated outputs, local model caches, and input videos should not be committed automatically.

## Installation

### Requirements

- Windows 11
- Python 3.12.10
- Git
- Visual Studio Code (recommended)
- FFmpeg on PATH when audio extraction is required
- NVIDIA GPU and compatible CUDA-enabled PyTorch for GPU acceleration (optional)

### Create the environment

Open PowerShell in the project directory:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
pip install -r requirements.txt
```

For the validated Windows environment, use the supplied constraints file and preserve the tested native dependency combination.

```powershell
pip install -c constraints-windows-py312.txt -r requirements.txt
```

Avoid installing multiple OpenCV distributions together. In particular, do not mix `opencv-python`, `opencv-python-headless`, and `opencv-contrib-python` in the same environment.

### Validate the environment

```powershell
python diagnose_environment.py
```

The diagnostic checks native bindings, MediaPipe Hands initialisation, and processing of an actual decoded video frame.

## Running the Pipeline

### Lightweight mode

```powershell
python main.py --input inputs\cleaning_test.mp4 --mode lightweight --device cpu --redacted --sample-fps 1
```

### Full mode

```powershell
python main.py --input inputs\cleaning_test.mp4 --mode full --device auto --redacted
```

### Batch processing

```powershell
python main.py --input inputs\ --batch --mode lightweight --redacted --sample-fps 1
```

### Custom model weights

```powershell
python main.py --input inputs\cleaning_test.mp4 --mode lightweight --weights path\to\custom-model.pt --redacted
```

Use the CLI help for all supported options:

```powershell
python main.py --help
```

## Activity Recognition and Interaction Reasoning

The system combines several types of evidence:

- Hand landmark positions and movement.
- Object bounding boxes and class labels.
- Hand-to-object geometric relationships.
- Motion intensity and temporal changes.
- Consecutive activity observations.

The interaction engine excludes person detections and large support surfaces from ordinary manipulation targets to reduce false hand-object associations.

Geometric overlap is not treated as proof of physical contact.

For cleaning activities, an optional colour-based cloth candidate detector can identify visually distinctive regions. Such detections are heuristic candidates, not trained-model classifications.

Activity labels such as `POSSIBLE_WIPING` express an evidence-based prediction rather than verified ground truth.

## Output Files

Each processed video produces an output directory containing available artifacts such as:

| File | Description |
|---|---|
| `video_summary.json` | Processing statistics and model availability |
| `frame_annotations.json` | Frame-level detections and predictions |
| `activity_segments.json` | Temporally grouped activity intervals |
| `interaction_events.json` | Hand-object interaction candidates |
| `object_detections.csv` | Object detection records |
| `video_features.csv` | Extracted visual and motion features |
| `hand_landmarks.parquet` | Structured hand landmark data |
| `annotated_video.mp4` | Rendered video with visual overlays |
| `checkpoint.json` | Processing checkpoint information |

Some outputs depend on installed optional dependencies and enabled rendering settings.

## Validation

The documented 1 FPS validation run on the household cleaning test clip reported:

| Metric | Reported result |
|---|---:|
| Sampled frames | 121 |
| MediaPipe hand detections | 142 |
| Frames containing hand detections | 85 |
| Yellow-cloth candidate detections | 187 |
| Hand-to-yellow-cloth candidate associations | 178 |
| Person/table interaction events | 0 |
| Activity segments | 1 |
| Possible wiping interval | 2s–120s |
| Possible wiping duration | 118 seconds |
| Automated tests | 7 passed |

The cleaning-cloth detections were generated using an HSV colour-based heuristic, not a trained cloth detector. The activity result is therefore labelled `POSSIBLE_WIPING`.

See [VALIDATION_REPORT.md](VALIDATION_REPORT.md) and [IMPLEMENTATION_AUDIT.md](IMPLEMENTATION_AUDIT.md) for implementation details, test coverage, and known limitations.

## Privacy and Responsible Use

The pipeline preserves the redacted-video requirement of the adapted EgoAnnotate workflow.

The `--redacted` flag is an explicit user confirmation; it does not perform video redaction.

Only process videos that have been appropriately reviewed and redacted according to the project's privacy requirements. Do not upload private or identifiable household footage without the necessary permission.

## Model and Asset Management

- The local CLIP ViT-B/32 cache is approximately 354 MB and is intentionally excluded from ordinary Git uploads because it exceeds GitHub's 100 MB individual-file limit.
- YOLO-World and custom model weights may require separate downloads or Git LFS.
- Standard COCO YOLO weights do not natively recognise many cleaning-specific objects such as cloths, mops, brooms, and sponges.
- Model availability and failures should be reported honestly; missing models must not be replaced with fabricated detections.

## Known Limitations

- Standard COCO object classes are insufficient for many household cleaning objects.
- Colour-based cloth detection can produce false positives when other objects have similar colours.
- Geometric hand-object proximity does not establish physical contact.
- Activity recognition remains probabilistic and depends on temporal sampling and available visual evidence.
- CLIP and optional model integrations require their respective model assets and compatible dependencies.
- GPU acceleration depends on the installed PyTorch and CUDA configuration.

## Troubleshooting

### MediaPipe DLL initialisation errors

Run:

```powershell
python diagnose_environment.py
```

Preserve the pinned native dependencies. The project uses MediaPipe initialisation before PyArrow because importing PyArrow first reproduced a native DLL load-order issue in the validated environment.

### No cleaning objects detected

Standard COCO weights do not include cloth, broom, mop, or sponge classes. Use compatible custom weights or the optional YOLO-World path.

### CPU versus GPU

Use `--device cpu` to force CPU processing. Use `--device auto` when a compatible GPU-enabled PyTorch installation is available.

## License

See the repository's [LICENSE](LICENSE) file for licensing terms.
