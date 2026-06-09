// 这是容器管理页面的接口API文件
import request from '@/utils/request'

export function getPod() {
  return request({
    url: '/pod/pod/',
    method: 'get'
  })
}
export function getPodResource() {
  return request({
    url: '/metrics/pod/',
    method: 'get'
  })
}
export function createPod(data) {
  return request({
    url: '/pod/pod/',
    method: 'post',
    data
  })
}
export function deletePod(data) {
  return request({
    url: '/pod/pod/',
    method: 'delete',
    data
  })
}
export function getPodPage(data) {
  return request({
    url: '/pod/search/',
    method: 'post',
    data
  })
}