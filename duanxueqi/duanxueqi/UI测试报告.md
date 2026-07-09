# 多人脸采集素材自动化清洗系统 — UI 测试报告

## 1. 文档信息

| 项目 | 内容 |
|---|---|
| 项目名称 | 多人脸采集素材自动化清洗系统 |
| 测试类型 | 微信小程序 UI 冒烟测试 |
| 测试端 | 微信小程序端 |
| 测试框架 | Jest + miniprogram-automator |
| 测试日期 | 2026-07-09 |
| 测试结论 | 通过 |

## 2. 测试范围

本次 UI 测试覆盖小程序核心页面的可达性与页面栈正确性：

| 页面 | 路径 | 说明 |
|---|---|---|
| 检测首页 | `pages/index/index` | 上传图片与检测入口页面 |
| 人脸库 | `pages/faces/faces` | 已注册人脸管理页面 |
| 历史记录 | `pages/history/history` | 检测历史列表页面 |
| 结果页 | `pages/result/result` | 检测结果展示页面 |

## 3. 测试环境

| 项 | 内容 |
|---|---|
| 小程序项目目录 | `D:\trae projects\OMS data\dxq-s-database\duanxueqi\duanxueqi\miniprogram` |
| 测试工程目录 | `D:\trae projects\OMS data\dxq-s-database\duanxueqi\duanxueqi` |
| 微信开发者工具 | `C:\Program Files (x86)\Tencent\微信web开发者工具` |
| 后端服务 | `http://101.36.121.223:8000` |
| 自动化端口 | `9420` |
| Node.js | `v24.18.0` |
| npm | `11.16.0` |

## 4. 执行命令

进入测试工程目录：

```powershell
cd "D:\trae projects\OMS data\dxq-s-database\duanxueqi\duanxueqi"
```

检查 UI 测试环境：

```powershell
npm run test:ui:doctor
```

执行 UI 测试：

```powershell
npm run test:ui
```

## 5. 测试用例

| 用例编号 | 用例名称 | 操作步骤 | 预期结果 | 实际结果 | 状态 |
|---|---|---|---|---|---|
| UI-001 | 首页可以打开并进入正确页面栈 | 执行 `reLaunch('/pages/index/index')`，读取 `pageStack()` 与 `currentPage()` | 当前页面为 `pages/index/index`，页面栈包含首页 | 当前页面与页面栈均正确 | 通过 |
| UI-002 | 可以切换到人脸库 tab 并进入正确页面栈 | 执行 `switchTab('/pages/faces/faces')`，读取 `pageStack()` 与 `currentPage()` | 当前页面为 `pages/faces/faces`，页面栈包含人脸库页面 | 当前页面与页面栈均正确 | 通过 |
| UI-003 | 可以切换到历史 tab 并进入正确页面栈 | 执行 `switchTab('/pages/history/history')`，读取 `pageStack()` 与 `currentPage()` | 当前页面为 `pages/history/history`，页面栈包含历史页面 | 当前页面与页面栈均正确 | 通过 |
| UI-004 | 结果页无数据时可以打开并进入正确页面栈 | 执行 `reLaunch('/pages/result/result')`，读取 `pageStack()` 与 `currentPage()` | 当前页面为 `pages/result/result`，页面栈包含结果页 | 当前页面与页面栈均正确 | 通过 |

## 6. 执行结果

测试执行输出：

```text
PASS tests/ui/smoke.test.js (28.658 s)
  微信小程序 UI 冒烟测试
    √ 首页可以打开并进入正确页面栈 (7018 ms)
    √ 可以切换到人脸库 tab 并进入正确页面栈 (6819 ms)
    √ 可以切换到历史 tab 并进入正确页面栈 (6370 ms)
    √ 结果页无数据时可以打开并进入正确页面栈 (6944 ms)

Test Suites: 1 passed, 1 total
Tests:       4 passed, 4 total
Snapshots:   0 total
Time:        28.844 s
Ran all test suites.
```

结果汇总：

| 指标 | 数量 |
|---|---:|
| 测试套件总数 | 1 |
| 通过测试套件 | 1 |
| 失败测试套件 | 0 |
| 测试用例总数 | 4 |
| 通过用例 | 4 |
| 失败用例 | 0 |
| 跳过用例 | 0 |

## 7. 测试代码

### 7.1 `package.json` 脚本

```json
{
  "scripts": {
    "test:ui": "jest --config jest.ui.config.js --runInBand",
    "test:ui:watch": "jest --config jest.ui.config.js --watch --runInBand",
    "test:ui:doctor": "node tests/ui/doctor.js",
    "backend:mock": "node tests/ui/mock-backend.js"
  },
  "devDependencies": {
    "jest": "^29.7.0",
    "miniprogram-automator": "^0.12.1"
  }
}
```

### 7.2 Jest 配置

文件：`jest.ui.config.js`

```js
module.exports = {
  testEnvironment: 'node',
  testMatch: ['<rootDir>/tests/ui/smoke.test.js'],
  setupFilesAfterEnv: ['<rootDir>/tests/ui/setup.js'],
  testTimeout: 120000,
  verbose: true
}
```

### 7.3 UI 冒烟测试代码

文件：`tests/ui/smoke.test.js`

```js
const fs = require('fs')
const automator = require('miniprogram-automator')
const { miniprogramRoot, nodePath, cliJsPath, devToolsDir } = require('./paths')

const launchOptions = {
  projectPath: miniprogramRoot,
  cliPath: nodePath,
  cwd: devToolsDir,
  args: [cliJsPath],
  trustProject: true,
  timeout: 90000
}

async function sleep(ms) {
  return new Promise(resolve => setTimeout(resolve, ms))
}

async function raceWithTimeout(label, promise, timeout = 30000) {
  let timer
  try {
    return await Promise.race([
      promise,
      new Promise((_, reject) => {
        timer = setTimeout(() => reject(new Error(`${label} 超时 ${timeout}ms`)), timeout)
      })
    ])
  } finally {
    clearTimeout(timer)
  }
}

async function routeAndAssert(miniProgram, routeAction, expectedPath, waitMs = 2500) {
  await raceWithTimeout(`跳转到 ${expectedPath}`, routeAction(), 30000)
  await sleep(waitMs)

  const stack = await raceWithTimeout('获取页面栈', miniProgram.pageStack(), 15000)
  const current = await raceWithTimeout('重新获取当前页面', miniProgram.currentPage(), 15000)

  expect(stack.map(page => page.path)).toContain(expectedPath)
  expect(current.path).toBe(expectedPath)

  return current
}

describe('微信小程序 UI 冒烟测试', () => {
  let miniProgram
  let autoSessionStartedByTest = false

  beforeAll(async () => {
    if (!fs.existsSync(nodePath) || !fs.existsSync(cliJsPath)) {
      throw new Error(
        `没有找到微信开发者工具运行文件：\nnode.exe: ${nodePath}\ncli.js: ${cliJsPath}\n` +
        '如果你的安装路径不同，请先设置环境变量 WECHAT_DEVTOOLS_DIR 指向微信开发者工具安装目录。'
      )
    }

    try {
      miniProgram = await automator.connect({ wsEndpoint: 'ws://127.0.0.1:9420' })
    } catch (err) {
      miniProgram = await automator.launch(launchOptions)
      autoSessionStartedByTest = true
    }
  })

  afterAll(async () => {
    if (miniProgram) {
      try {
        if (autoSessionStartedByTest) {
          await miniProgram.close()
        } else {
          await miniProgram.disconnect()
        }
      } catch (err) {
        // ignore
      }
    }
  })

  test('首页可以打开并进入正确页面栈', async () => {
    await routeAndAssert(
      miniProgram,
      () => miniProgram.reLaunch('/pages/index/index'),
      'pages/index/index'
    )
  })

  test('可以切换到人脸库 tab 并进入正确页面栈', async () => {
    await routeAndAssert(
      miniProgram,
      () => miniProgram.switchTab('/pages/faces/faces'),
      'pages/faces/faces',
      3000
    )
  })

  test('可以切换到历史 tab 并进入正确页面栈', async () => {
    await routeAndAssert(
      miniProgram,
      () => miniProgram.switchTab('/pages/history/history'),
      'pages/history/history'
    )
  })

  test('结果页无数据时可以打开并进入正确页面栈', async () => {
    await routeAndAssert(
      miniProgram,
      () => miniProgram.reLaunch('/pages/result/result'),
      'pages/result/result'
    )
  })
})
```

### 7.4 微信开发者工具路径配置

文件：`tests/ui/paths.js`

```js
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
```

## 8. 测试结论

本次微信小程序 UI 冒烟测试通过。测试验证了核心页面的打开、tab 切换和页面栈状态，结果满足交付要求。
