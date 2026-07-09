"""
启动脚本 —— 开发/生产通用入口。

开发模式：python run.py          （从 backend/ 目录执行）
生产模式：python run.py --prod
"""

import sys
import uvicorn

PROD = '--prod' in sys.argv

if __name__ == '__main__':
    uvicorn.run(
        'app:app',
        host='0.0.0.0',
        port=8000,
        reload=not PROD,
        # 从 backend/ 目录运行时，当前目录就是 backend/，
        # 只监控 .py 源码文件，排除 venv/ 等目录
        reload_excludes=['venv/**', '.git/**', '__pycache__/**', '*.pyc'] if not PROD else None,
        log_level='info',
    )
