/**
 * 历史记录页 —— 本地存储的检测记录列表
 */
const app = getApp()

Page({
  data: {
    history: []
  },

  onShow() {
    this.loadHistory()
  },

  /**
   * 加载本地历史记录
   */
  loadHistory() {
    try {
      const history = wx.getStorageSync('history') || []
      this.setData({ history })
    } catch (e) {
      this.setData({ history: [] })
    }
  },

  /**
   * 查看详情 → 跳转结果页
   */
  viewDetail(e) {
    const index = e.currentTarget.dataset.index
    const record = this.data.history[index]
    if (!record) return

    // 将选中记录写入全局数据
    app.globalData.currentResult = record

    wx.navigateTo({
      url: '/pages/result/result'
    })
  },

  /**
   * 确认清空历史
   */
  confirmClear() {
    wx.showModal({
      title: '清空历史',
      content: '确定要清空所有检测记录吗？',
      confirmText: '清空',
      confirmColor: '#e74c3c',
      success: (res) => {
        if (res.confirm) {
          this.clearHistory()
        }
      }
    })
  },

  /**
   * 执行清空
   */
  clearHistory() {
    try {
      wx.removeStorageSync('history')
      app.globalData.history = []
      this.setData({ history: [] })
      wx.showToast({ title: '已清空', icon: 'success' })
    } catch (e) {
      wx.showToast({ title: '清空失败', icon: 'none' })
    }
  },

  /**
   * 格式化时间
   */
  formatTime(iso) {
    try {
      const d = new Date(iso)
      const pad = n => String(n).padStart(2, '0')
      return `${pad(d.getMonth()+1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`
    } catch (e) {
      return iso
    }
  },

  /**
   * 汇总座位分布
   */
  summarizeSeats(faces) {
    if (!faces || faces.length === 0) return []
    const seatMap = {
      'master_driver': '主驾',
      'co_driver': '副驾',
      'posterior_left': '后排左',
      'posterior_middle': '后排中',
      'posterior_right': '后排右'
    }
    const seats = faces.map(f => seatMap[f.seat] || f.seat || '未知')
    return [...new Set(seats)]
  },

  /**
   * 跳转首页
   */
  goIndex() {
    wx.switchTab({ url: '/pages/index/index' })
  }
})
