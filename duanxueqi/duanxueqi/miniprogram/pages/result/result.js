/**
 * 结果详情页
 */
const app = getApp()

Page({
  data: {
    result: null,
    recognizedCount: 0,
    newCount: 0,
    // 5 个座位的位置定义
    seatPositions: [
      { name: 'co_driver',       label: '副驾' },
      { name: 'master_driver',   label: '主驾' },
      { name: 'posterior_left',  label: '后排左' },
      { name: 'posterior_middle',label: '后排中' },
      { name: 'posterior_right', label: '后排右' }
    ]
  },

  onLoad(options) {
    // 从全局数据或页面参数获取结果
    const result = app.globalData.currentResult
    if (result) {
      const recognized = result.faces.filter(f => !f.is_new).length
      const newReg = result.faces.filter(f => f.is_new).length
      this.setData({
        result,
        recognizedCount: recognized,
        newCount: newReg
      })
    }
  },

  /**
   * 点击查看大图
   */
  previewImage() {
    const base64 = this.data.result?.annotated_image || this.data.result?.thumbnail
    if (!base64) return

    // 将 base64 保存为临时文件再预览
    const fs = wx.getFileSystemManager()
    const filePath = `${wx.env.USER_DATA_PATH}/preview_${Date.now()}.jpg`
    try {
      fs.writeFileSync(filePath, wx.base64ToArrayBuffer(base64), 'binary')
      wx.previewImage({
        urls: [filePath],
        current: filePath
      })
    } catch (e) {
      wx.showToast({ title: '预览失败', icon: 'none' })
    }
  },

  /**
   * 座位标签翻译
   */
  seatLabel(seat) {
    const map = {
      'master_driver': '主驾',
      'co_driver': '副驾',
      'posterior_left': '后排左',
      'posterior_middle': '后排中',
      'posterior_right': '后排右',
      'unknown': '未知'
    }
    return map[seat] || seat
  },

  /**
   * 格式化时间
   */
  formatTime(iso) {
    try {
      const d = new Date(iso)
      const pad = n => String(n).padStart(2, '0')
      return `${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`
    } catch (e) {
      return iso
    }
  },

  /**
   * 跳转首页
   */
  goIndex() {
    wx.switchTab({ url: '/pages/index/index' })
  }
})
