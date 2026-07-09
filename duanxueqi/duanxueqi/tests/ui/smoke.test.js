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
