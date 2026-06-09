// 这是计算任务管理页面的接口API文件
import request from '@/utils/request'


export function getSTK() {
  return request({
    url: '/node/stk/',
    method: 'get'
  })
}
export function getColony() {
    return request({
      url: '/cluster/division/',
      method: 'get'
    })
  }

// ===== 以下为新增的推理调度 API =====

/**
 * 计算策略权重（代理 Java /weight/ 接口）
 * @param {Object} data - {a, b, c, d}  策略选择 (0 或 1)
 * @returns {Promise} - {a, b, c, d} 权重值
 */
export function getInferenceWeight(data) {
  return request({
    url: '/inference/weight/',
    method: 'post',
    data
  })
}

/**
 * 同步推理调度（上传图片 + 权重 → 后端调度 + 推理 → 返回结果）
 * @param {FormData} formData - 包含 image(File), a, b, c, d, size
 * @returns {Promise} - {nodeName, nodeIp, result(base64), taskSizeBytes}
 */
export function dispatchInference(formData) {
  return request({
    url: '/inference/dispatch/',
    method: 'post',
    data: formData,
    headers: { 'Content-Type': 'multipart/form-data' },
    timeout: 120000  // 推理可能较慢，120秒超时
  })
}

/**
 * 异步推理调度（上传图片 + 权重 → 进入离线队列 → 立即返回 taskId）
 * @param {FormData} formData - 包含 image(File), a, b, c, d, size（可选）, destination（目标节点，与后端 request.data.get('destination') 一致）
 */
export function submitInferenceQueue(formData) {
  return request({
    url: '/inference/queue/submit/',
    method: 'post',
    data: formData,
    headers: { 'Content-Type': 'multipart/form-data' }
  })
}

/**
 * 异步结果查询
 * @param {String} taskId 
 */
export function queryInferenceQueueResult(taskId) {
  return request({
    url: `/inference/queue/result/${taskId}/`,
    method: 'get'
  })
}
