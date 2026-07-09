/**
 * 人脸库管理页 —— 查看/删除已注册人脸
 */
const api = require('../../utils/api')

Page({
  data: {
    faces: [],
    loading: false,
    error: ''
  },

  onShow() {
    this.loadFaces()
  },

  /**
   * 加载人脸列表
   */
  async loadFaces() {
    this.setData({ loading: true, error: '' })

    try {
      const res = await api.getFaces()
      this.setData({
        faces: res.faces || [],
        loading: false
      })
    } catch (err) {
      this.setData({
        loading: false,
        error: err.message || '加载失败'
      })
    }
  },

  /**
   * 确认删除某个人脸
   */
  confirmDelete(e) {
    const faceId = e.currentTarget.dataset.id

    wx.showModal({
      title: '确认删除',
      content: `确定要删除 ${faceId} 吗？\n此操作不可恢复。`,
      confirmText: '删除',
      confirmColor: '#e74c3c',
      success: async (res) => {
        if (res.confirm) {
          await this.deleteFace(faceId)
        }
      }
    })
  },

  /**
   * 执行删除
   */
  async deleteFace(faceId) {
    wx.showLoading({ title: '删除中...' })

    try {
      await api.deleteFace(faceId)
      wx.hideLoading()
      wx.showToast({ title: '已删除', icon: 'success' })
      this.loadFaces()
    } catch (err) {
      wx.hideLoading()
      wx.showToast({ title: err.message || '删除失败', icon: 'none' })
    }
  },

  /**
   * 确认重置数据库
   */
  confirmReset() {
    wx.showModal({
      title: '⚠️ 重置数据库',
      content: '此操作将删除所有已注册人脸数据，不可恢复。确定继续？',
      confirmText: '确认重置',
      confirmColor: '#e74c3c',
      success: async (res) => {
        if (res.confirm) {
          await this.resetDb()
        }
      }
    })
  },

  /**
   * 执行重置
   */
  async resetDb() {
    wx.showLoading({ title: '重置中...' })

    try {
      await api.resetDatabase()
      wx.hideLoading()
      wx.showToast({ title: '数据库已重置', icon: 'success' })
      this.setData({ faces: [] })
    } catch (err) {
      wx.hideLoading()
      wx.showToast({ title: err.message || '重置失败', icon: 'none' })
    }
  }
})
