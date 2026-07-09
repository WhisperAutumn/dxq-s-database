/**
 * API 请求封装 —— 统一错误处理、loading 控制
 */
const config = require('./config')

/**
 * 基础请求
 */
function request(method, url, data = {}, options = {}) {
  const app = getApp()
  const baseUrl = config.apiBaseUrl

  return new Promise((resolve, reject) => {
    wx.request({
      url: `${baseUrl}${url}`,
      method,
      data,
      timeout: options.timeout || config.requestTimeout,
      header: {
        'Content-Type': 'application/json'
      },
      success(res) {
        if (res.statusCode === 200) {
          resolve(res.data)
        } else {
          const msg = res.data?.detail || `服务器错误 (${res.statusCode})`
          reject(new Error(msg))
        }
      },
      fail(err) {
        if (err.errMsg.includes('timeout')) {
          reject(new Error('请求超时，请检查网络'))
        } else {
          reject(new Error('网络异常，请检查网络连接'))
        }
      }
    })
  })
}

/**
 * 上传图片并检测人脸
 * @param {string} filePath - 图片本地路径
 * @param {function} onProgress - 上传进度回调 (0-100)
 * @returns {Promise<Object>} 检测结果
 */
function uploadImage(filePath, onProgress) {
  const app = getApp()
  const baseUrl = config.apiBaseUrl

  return new Promise((resolve, reject) => {
    const uploadTask = wx.uploadFile({
      url: `${baseUrl}/api/upload`,
      filePath,
      name: 'file',
      timeout: config.uploadTimeout,
      success(res) {
        try {
          const data = JSON.parse(res.data)
          if (res.statusCode === 200) {
            resolve(data)
          } else {
            reject(new Error(data.detail || `上传失败 (${res.statusCode})`))
          }
        } catch (e) {
          reject(new Error('响应数据解析失败'))
        }
      },
      fail(err) {
        if (err.errMsg.includes('timeout')) {
          reject(new Error('处理超时，请重试'))
        } else {
          reject(new Error('网络异常，上传失败'))
        }
      }
    })

    // 上传进度回调
    if (onProgress) {
      uploadTask.onProgressUpdate((res) => {
        onProgress(res.progress)
      })
    }
  })
}

/**
 * 获取已注册人脸列表
 */
function getFaces() {
  return request('GET', '/api/faces')
}

/**
 * 删除指定人脸
 * @param {string} faceId - 人脸 ID，如 "Face001"
 */
function deleteFace(faceId) {
  return request('DELETE', `/api/faces/${faceId}`)
}

/**
 * 重置人脸数据库
 */
function resetDatabase() {
  return request('POST', '/api/reset')
}

/**
 * 健康检查
 */
function healthCheck() {
  return request('GET', '/api/health')
}

module.exports = {
  uploadImage,
  getFaces,
  deleteFace,
  resetDatabase,
  healthCheck
}
