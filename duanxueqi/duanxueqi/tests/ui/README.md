# 微信小程序 UI 自动化测试

本目录使用 `miniprogram-automator` + `jest` 对 `miniprogram` 目录下的微信小程序做 UI 冒烟测试。

## 首次使用

1. 打开微信开发者工具。
2. 进入“设置 / 安全设置”，开启“服务端口”。
3. 在微信开发者工具中导入项目：

   ```text
   D:\trae projects\OMS data\dxq-s-database\duanxueqi\duanxueqi\miniprogram
   ```

4. 在本目录的上两级项目目录安装依赖：

   ```bash
   cd "D:\trae projects\OMS data\dxq-s-database\duanxueqi\duanxueqi"
   npm install
   ```

5. 运行 UI 测试：

   ```bash
   npm run test:ui
   ```

## 如果找不到微信开发者工具 CLI

测试脚本会自动查找常见安装路径下的 `cli.bat`。如果你的微信开发者工具安装在其他位置，请先设置环境变量：

```bash
export WECHAT_DEVTOOLS_CLI="C:\\你的安装路径\\微信web开发者工具\\cli.bat"
npm run test:ui
```

Windows PowerShell 可使用：

```powershell
$env:WECHAT_DEVTOOLS_CLI="C:\你的安装路径\微信web开发者工具\cli.bat"
npm run test:ui
```

## 已覆盖的冒烟测试

- 首页可以打开并显示“点击拍照或选择图片”。
- 可以切换到“人脸库” tab。
- 可以切换到“历史” tab。
- 结果页无数据时显示“去检测”。
