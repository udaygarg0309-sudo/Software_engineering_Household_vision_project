from pathlib import Path
import subprocess
def extract_audio(video, output):
    output=Path(output); output.parent.mkdir(parents=True,exist_ok=True)
    try:
        subprocess.run(["ffmpeg","-y","-i",str(video),"-vn","-ac","1","-ar","16000",str(output)],check=True,capture_output=True,timeout=120)
        return output if output.exists() else None
    except (FileNotFoundError, subprocess.SubprocessError): return None
