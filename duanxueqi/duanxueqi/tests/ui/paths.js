const fs = require('fs')
const path = require('path')

const projectRoot = path.resolve(__dirname, '..', '..')
const miniprogramRoot = path.join(projectRoot, 'miniprogram')

const installDirCandidates = [
  process.env.WECHAT_DEVTOOLS_DIR,
  'C:\\Program Files (x86)\\Tencent\\微信web开发者工具',
  'C:\\Program Files\\Tencent\\微信web开发者工具',
  'C:\\Program Files (x86)\\Tencent\\微信开发者工具',
  'C:\\Program Files\\Tencent\\微信开发者工具'
].filter(Boolean)

const cliCandidates = [
  process.env.WECHAT_DEVTOOLS_CLI,
  ...installDirCandidates.map(dir => path.join(dir, 'cli.bat'))
].filter(Boolean)

const cliPath = cliCandidates.find(candidate => fs.existsSync(candidate)) || cliCandidates[0]
const devToolsDir = installDirCandidates.find(candidate => fs.existsSync(candidate)) || path.dirname(cliPath)
const nodePath = path.join(devToolsDir, 'node.exe')
const cliJsPath = path.join(devToolsDir, 'cli.js')

module.exports = {
  projectRoot,
  miniprogramRoot,
  cliPath,
  devToolsDir,
  nodePath,
  cliJsPath
}
