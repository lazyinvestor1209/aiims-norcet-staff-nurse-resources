#!/usr/bin/env bash
set -euo pipefail
cd "${FRAME_DIR:?}"
# Local original foley; use a licensed/approved standalone narration if desired, never generate it here.
# Exactly 120 independently rendered frames at 24fps. No optical flow, frame duplication or scaling.
cat > captions.ass <<'ASS'
[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Noto Sans Devanagari,38,&H00FFFFFF,&H000000FF,&H00171920,&H900C131C,1,0,0,0,100,100,0,0,3,12,0,2,100,100,44,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:00:01.75,Default,,0,0,0,,देर रात हरि घर लौट रहा था...
Dialogue: 0,0:00:01.75,0:00:03.50,Default,,0,0,0,,अचानक घंटी अपने आप बज उठी।
Dialogue: 0,0:00:03.50,0:00:05.00,Default,,0,0,0,,लेकिन वहाँ कोई नहीं था...
ASS
# On Blender builds with OIDN, set DENOISE_OPTS='' to preserve denoised native render.
DENOISE_OPTS=""
if [[ "${RENDER_BACKEND:?}" == ubuntu-blender ]]; then DENOISE_OPTS="nlmeans=s=9:p=5:r=11,unsharp=5:5:0.35:5:5:0,"; fi
ffmpeg -y -hide_banner -loglevel warning -filter_threads 2 -filter_complex_threads 2 -framerate 24 -start_number 0 -i sharp_%03d.png -i ../foley.wav \
-filter_complex "[1:a]atrim=start=1.5:end=3.25,asetpts=PTS-STARTPTS,afade=t=in:d=0.04,afade=t=out:st=1.71:d=0.04[a0];[1:a]atrim=start=4.125:end=5.875,asetpts=PTS-STARTPTS,afade=t=in:d=0.04,afade=t=out:st=1.71:d=0.04[a1];[1:a]atrim=start=7.25:end=8.75,asetpts=PTS-STARTPTS,afade=t=in:d=0.04,afade=t=out:st=1.42:d=0.08[a2];[a0][a1][a2]concat=n=3:v=0:a=1[a]" \
-map 0:v -map '[a]' -vf "${DENOISE_OPTS}ass=captions.ass,format=yuv420p" -c:v libx264 -preset slow -crf 17 -r 24 -frames:v 120 -t 5 -c:a aac -b:a 160k -movflags +faststart -threads 3 ../village-sharp-native-5s.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames:format=duration,size -of json ../village-sharp-native-5s.mp4
ffmpeg -v error -i ../village-sharp-native-5s.mp4 -f null -
