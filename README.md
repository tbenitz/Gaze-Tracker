# GazeTrack

Scene-aware gaze target estimation for local video, using Gaze-LLE DINOv3 ONNX variants Atto, Femto, Pico, N, S, M, L, X, and XL and the DEIMv2 head detector. The site downloads only the chosen AI model and caches it in IndexedDB. Video frames remain in the browser.

Live site: https://tbenitz.github.io/Gaze-Tracker/

## Publishing with models

The GitHub Actions workflow downloads all ten public model release assets and checks each file's exact byte count and SHA-256 hash from `models/manifest.json`. It publishes the files in the Pages artifact under `models/`, alongside the HTML. The model files are not committed as huge Git blobs. The total model payload is approximately 735 MB. 

**Repository Settings → Pages → Build and deployment → Source → GitHub Actions** must be selected. Then run **Publish GazeTrack with verified AI models** in the Actions tab (or push an applicable change to main). 

To check a frame, start with Pico, 1–3 FPS, one person, auto acceleration, and Test current frame only. If the selected model does not initialize, use the diagnostic logs; the local ONNX import installer is still available.

## Licenses

See MODEL-NOTICES.html and the LICENSES directory. Model weights are the published, unmodified upstream ONNX exports. DEIMv2 is provided for non-commercial use; DINOv3-derived models are subject to the DINOv3 license.
