/**
 * 全局配置 —— 部署到正式环境前修改此处
 */
const config = {
  // 后端 API 地址（生产环境必须是 HTTPS）
  // 开发时可用本地 IP：http://192.168.x.x:8000
  // 注意：微信小程序要求 request 合法域名已备案且 HTTPS
  apiBaseUrl: 'http://101.36.121.223:8000',

  // 上传超时（毫秒），图片上传+检测需要较长时间
  uploadTimeout: 60000,

  // 请求超时
  requestTimeout: 15000
}

module.exports = config
