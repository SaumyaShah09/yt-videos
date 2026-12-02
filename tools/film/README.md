Cutout film pipeline (Drive new-try pack only).
1. Download pack plates and cutouts from Drive (download_file_content), crop cutouts to bbox, height 1400, set plates 2880x1920, into web/ as set_*.jpg and cut_*.png.
2. Write script.py (BEATS) for the chosen story, run: python3 tts_all.py hf_alpha 1.08 (Kokoro via kokoro-onnx, model files from the kokoro-onnx GitHub release model-files-v1.0).
3. Edit PLAN in web/film.html for the story, render frames with render.py, mux with ffmpeg loudnorm -15 LUFS, encode CRF 25.
On-video text: only caption and watermark.
