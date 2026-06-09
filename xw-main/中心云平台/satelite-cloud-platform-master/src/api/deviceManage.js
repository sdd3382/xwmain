// 这是节点管理页面的接口API文件
import request from '@/utils/request'

export function getCloudNode() {
  return request({
    url: 'node/node/cloud/',
    method: 'get'
  })
}
export function getEdgeNode() {
  return request({
    url: 'node/node/',
    method: 'get'
  })
}
export function getNodeResource() {
  return request({
    url: '/metrics/node/',
    method: 'get'
  })
}
export function getNodePage(data) {
  return request({
    url: '/node/search/',
    method: 'post',
    data
  })
}
