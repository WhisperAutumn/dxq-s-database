const http = require('http')

const port = Number(process.env.UI_MOCK_BACKEND_PORT || process.env.PORT || 8000)
let faces = []

const tinyJpegBase64 = '/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAP//////////////////////////////////////////////////////////////////////////////////////2wBDAf//////////////////////////////////////////////////////////////////////////////////////wAARCAABAAEDASIAAhEBAxEB/8QAFQABAQAAAAAAAAAAAAAAAAAAAAX/xAAUEAEAAAAAAAAAAAAAAAAAAAAA/9oADAMBAAIQAxAAAAH/xAAUEAEAAAAAAAAAAAAAAAAAAAAA/9oACAEBAAEFAqf/xAAUEQEAAAAAAAAAAAAAAAAAAAAA/9oACAEDAQE/ASP/xAAUEQEAAAAAAAAAAAAAAAAAAAAA/9oACAECAQE/ASP/xAAUEAEAAAAAAAAAAAAAAAAAAAAA/9oACAEBAAY/Al//xAAUEAEAAAAAAAAAAAAAAAAAAAAA/9oACAEBAAE/IV//2gAMAwEAAgADAAAAEP/EABQRAQAAAAAAAAAAAAAAAAAAABD/2gAIAQMBAT8QH//EABQRAQAAAAAAAAAAAAAAAAAAABD/2gAIAQIBAT8QH//EABQQAQAAAAAAAAAAAAAAAAAAABD/2gAIAQEAAT8QH//Z'

function sendJson(res, statusCode, body) {
  const data = JSON.stringify(body)
  res.writeHead(statusCode, {
    'Content-Type': 'application/json; charset=utf-8',
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Methods': 'GET,POST,DELETE,OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type'
  })
  res.end(data)
}

function readBody(req) {
  return new Promise((resolve, reject) => {
    const chunks = []
    req.on('data', chunk => chunks.push(chunk))
    req.on('end', () => resolve(Buffer.concat(chunks)))
    req.on('error', reject)
  })
}

const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, `http://${req.headers.host || '127.0.0.1'}`)

  if (req.method === 'OPTIONS') {
    return sendJson(res, 204, {})
  }

  if (req.method === 'GET' && url.pathname === '/api/health') {
    return sendJson(res, 200, {
      status: 'ok',
      model_loaded: true,
      db_total: faces.length
    })
  }

  if (req.method === 'GET' && url.pathname === '/api/faces') {
    return sendJson(res, 200, {
      total: faces.length,
      faces
    })
  }

  if (req.method === 'POST' && url.pathname === '/api/reset') {
    faces = []
    return sendJson(res, 200, { message: '数据库已重置' })
  }

  if (req.method === 'DELETE' && url.pathname.startsWith('/api/faces/')) {
    const faceId = decodeURIComponent(url.pathname.replace('/api/faces/', ''))
    const before = faces.length
    faces = faces.filter(face => face.id !== faceId)
    if (faces.length === before) {
      return sendJson(res, 404, { detail: `人脸 ${faceId} 不存在` })
    }
    return sendJson(res, 200, { message: `已删除 ${faceId}` })
  }

  if (req.method === 'POST' && url.pathname === '/api/upload') {
    await readBody(req)
    const faceId = `Face${String(faces.length + 1).padStart(3, '0')}`
    faces.push({
      id: faceId,
      description: 'UI 测试模拟人脸',
      created_at: new Date().toISOString()
    })

    return sendJson(res, 200, {
      total_faces: 1,
      recognized: 0,
      new_registered: 1,
      annotated_image: tinyJpegBase64,
      faces: [{
        face_id: faceId,
        is_new: true,
        similarity: 0,
        seat: 'master_driver',
        seat_cn: '主驾',
        gender: 1,
        age: 28,
        bbox: [10, 10, 80, 80]
      }]
    })
  }

  sendJson(res, 404, { detail: 'Not Found' })
})

server.listen(port, '0.0.0.0', () => {
  console.log(`UI mock backend listening on http://127.0.0.1:${port}`)
  console.log(`Health check: http://127.0.0.1:${port}/api/health`)
})

function shutdown() {
  server.close(() => process.exit(0))
}

process.on('SIGINT', shutdown)
process.on('SIGTERM', shutdown)
