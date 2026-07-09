import importlib
import sys

print(sys.executable)
print(sys.version)
for name in ['fastapi', 'uvicorn', 'cv2', 'insightface', 'numpy', 'onnxruntime']:
    try:
        importlib.import_module(name)
        print(f'{name}: ok')
    except Exception as exc:
        print(f'{name}: missing/error: {exc.__class__.__name__}: {exc}')
        raise
