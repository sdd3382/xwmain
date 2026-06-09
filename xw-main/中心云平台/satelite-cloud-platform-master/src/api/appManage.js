// 这是应用管理页面的接口API文件
import request from '@/utils/request'

export function getDeploymentPage(data) {
  return request({
    url: '/deployment/search/',
    method: 'post',
    data
  })
}
export function getDeployment() {
  return request({
    url: '/deployment/deployment/',
    method: 'get'
  })
}
export function createDeployment(data) {
  return request({
    url: '/deployment/deployment/',
    method: 'post',
    data
  })
}
export function deleteDeployment(data) {
  return request({
    url: '/deployment/deployment/',
    method: 'delete',
    data
  })
}