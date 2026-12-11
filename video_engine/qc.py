"""Machine-checkable media gates. These checks complement, never replace, viewing/listening."""
from .adapters.ffmpeg import FFmpegAdapter

class QCFailure(RuntimeError): pass

def inspect_delivery(path: str, expected_width: int|None=None, expected_height: int|None=None, expected_fps: float|None=None) -> dict:
    info=FFmpegAdapter().inspect(path); streams=info.get("streams",[])
    video=next((s for s in streams if s.get("codec_type")=="video"),None)
    audio=next((s for s in streams if s.get("codec_type")=="audio"),None)
    findings=[]
    if not video: findings.append("missing video stream")
    else:
        if expected_width and video.get("width")!=expected_width: findings.append("unexpected width")
        if expected_height and video.get("height")!=expected_height: findings.append("unexpected height")
        if expected_fps:
            rate=video.get("avg_frame_rate","0/1").split("/")
            actual=float(rate[0])/float(rate[1]) if len(rate)==2 and float(rate[1]) else 0
            if abs(actual-expected_fps)>0.02: findings.append(f"unexpected fps: {actual}")
    if not audio: findings.append("missing audio stream (if audio is required)")
    return {"artifact":path,"duration":info.get("format",{}).get("duration"),"video":video,"audio":audio,"findings":findings,"status":"fail" if findings else "pass","review_limit":"metadata only; encoded motion and audio still require human/agent playback review"}
