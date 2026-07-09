const fs = require('fs')
const { miniprogramRoot, cliPath, devToolsDir, nodePath, cliJsPath } = require('./paths')

console.log('小程序项目目录：')
console.log(miniprogramRoot)
console.log(fs.existsSync(miniprogramRoot) ? '✅ 已找到小程序目录' : '❌ 没有找到小程序目录')
console.log('')

console.log('微信开发者工具目录：')
console.log(devToolsDir)
console.log(fs.existsSync(devToolsDir) ? '✅ 已找到安装目录' : '❌ 没有找到安装目录')
console.log('')

console.log('微信开发者工具 CLI：')
console.log(cliPath)
console.log(fs.existsSync(cliPath) ? '✅ 已找到 cli.bat' : '❌ 没有找到 cli.bat')
console.log('')

console.log('自动化启动文件：')
console.log(nodePath)
console.log(fs.existsSync(nodePath) ? '✅ 已找到 node.exe' : '❌ 没有找到 node.exe')
console.log(cliJsPath)
console.log(fs.existsSync(cliJsPath) ? '✅ 已找到 cli.js' : '❌ 没有找到 cli.js')
console.log('')

if (!fs.existsSync(nodePath) || !fs.existsSync(cliJsPath)) {
  console.log('处理方法：')
  console.log('1. 打开微信开发者工具的安装目录，确认里面有 node.exe 和 cli.js。')
  console.log('2. 用环境变量 WECHAT_DEVTOOLS_DIR 指向安装目录，例如 PowerShell：')
  console.log('$env:WECHAT_DEVTOOLS_DIR="C:\\你的安装路径\\微信web开发者工具"')
  console.log('npm run test:ui')
}
