App({
  onLaunch() {
    // 检查是否有历史记录存储
    const history = wx.getStorageSync('history') || []
    this.globalData.history = history
  },

  globalData: {
    // 后端 API 地址 → 部署时修改为实际 HTTPS 域名
    apiBaseUrl: 'https://your-domain.com',
    // 当前检测结果（跨页面共享）
    currentResult: null,
    // 历史记录列表
    history: []
  }
})
