/**
 * 首页 —— 拍照/选图 → 上传检测 → 展示结果
 */
const api = require('../../utils/api')
const app = getApp()

Page({
  data: {
    // 当前选中的图片路径
    imagePath: '',
    // 是否正在上传/检测
    uploading: false,
    // 上传进度 0-100
    progress: 0,
    // 是否正在等待结果
    loading: false,
    // 检测结果
    result: null,
    // 错误信息
    error: ''
  },

  onShow() {
    // 每次显示页面时刷新历史计数（如有 tabBar 上的 badge 等需求）
  },

  /**
   * 选择图片 —— 支持拍照或从相册选取
   */
  chooseImage() {
    const that = this
    wx.showActionSheet({
      itemList: ['拍照', '从相册选择'],
      success(res) {
        const sourceType = res.tapIndex === 0 ? ['camera'] : ['album']
        wx.chooseMedia({
          count: 1,
          mediaType: ['image'],
          sourceType,
          sizeType: ['compressed'],
          success(result) {
            const tempFilePath = result.tempFiles[0].tempFilePath
            that.setData({
              imagePath: tempFilePath,
              result: null,
              error: ''
            })
          },
          fail(err) {
            if (!err.errMsg.includes('cancel')) {
              wx.showToast({ title: '选择图片失败', icon: 'none' })
            }
          }
        })
      }
    })
  },

  /**
   * 开始检测
   */
  async startDetect() {
    if (!this.data.imagePath) {
      wx.showToast({ title: '请先选择图片', icon: 'none' })
      return
    }

    this.setData({
      uploading: true,
      progress: 0,
      loading: false,
      result: null,
      error: ''
    })

    try {
      const result = await api.uploadImage(this.data.imagePath, (progress) => {
        this.setData({ progress })
      })

      // 保存结果到全局 + 历史记录
      app.globalData.currentResult = result
      this.saveToHistory(result)

      this.setData({
        uploading: false,
        loading: false,
        result,
        progress: 100
      })
    } catch (err) {
      this.setData({
        uploading: false,
        loading: false,
        error: err.message || '检测失败，请重试'
      })
    }
  },

  /**
   * 保存检测结果到本地历史
   */
  saveToHistory(result) {
    try {
      const history = wx.getStorageSync('history') || []
      history.unshift({
        id: Date.now(),
        time: new Date().toISOString(),
        total_faces: result.total_faces,
        faces: result.faces,
        thumbnail: result.annotated_image  // base64 缩略图
      })
      // 最多保留 50 条历史
      if (history.length > 50) {
        history.splice(50)
      }
      wx.setStorageSync('history', history)
      app.globalData.history = history
    } catch (e) {
      console.warn('保存历史记录失败:', e)
    }
  },

  /**
   * 重置，继续检测下一张
   */
  resetDetect() {
    this.setData({
      imagePath: '',
      result: null,
      error: '',
      progress: 0
    })
  },

  /**
   * 重试（出错后）
   */
  retry() {
    this.setData({ error: '' })
    this.startDetect()
  },

  /**
   * 跳转历史页
   */
  viewHistory() {
    wx.switchTab({ url: '/pages/history/history' })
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
  }
})
