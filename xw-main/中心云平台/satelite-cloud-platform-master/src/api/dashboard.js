// 这是平台总览页面和大屏的接口API文件
import request from '@/utils/request'

export function getDeployment() {
  return request({
    url: '/metrics/deployment',
    method: 'get'
  })
}
export function getDeploymentList() { // 404？
  return request({
    url: '/deployment/deployment/',
    method: 'get'
  })
}
export function getNodeRes() { // 查询节点资源
  return request({
    url: '/metrics/node/',
    method: 'get'
  })
}
export function getPodRes() { // 查询容器资源
  return request({
    url: '/metrics/pod/',
    method: 'get'
  })
}
export function getNode() {
  return request({
    url: '/node/node/',
    method: 'get'
  })
}
export function getAllNodes() {
  return request({
    url: '/node/node/?name=all',
    method: 'get'
  })
}
export function getCloudNode() {
  return request({
    url: '/node/node/cloud/',
    method: 'get'
  })
}
export function getPod() {
  return request({
    url: '/pod/pod/',
    method: 'get'
  })
}
export function getPod2() {
  return request({
    url: '/metrics/pod/',
    method: 'get'
  })
}
//总览新加的
export function getMergeNoden(data) { // 边缘节点数量
  return request({
    url: '/monitor/monitor/NodeNum/',
    method: 'post',
    data
  })
}
export function getAllCpuUsage(data) { // CPU占用
  return request({
    url: '/monitor/monitor/AllCpuUsage/',
    method: 'post',
    data
  })
}
export function getAllMemUsage(data) { // 内存占用
  return request({
    url: '/monitor/monitor/AllMemUsage/',
    method: 'post',
    data
  })
}
export function getContainerStatus() { // 容器状态
  return request({
    url: '/pod/container/',
    method: 'get',
  })
}
export function getContainerInnodes() { // 节点容器数量
  return request({
    url: '/pod/innodes/',
    method: 'get',
  })
}
export function getContainerImage() { // 节点镜像
  return request({
    url: '/node/image/',
    method: 'get',
  })
}
// 网络拓扑：直接读取 Django 后端的 topology.json
export function getNetworkTopology(params) {
  return request({
    url: '/inference/topology/',
    method: 'get',
    params
  })
}
// 大屏
export function getMessageNum() { // 报文数量
  return request({
    url: '/monitor/monitor/AllTransmit/',
    method: 'post'
  })
}
export function getWarnMessage() { // 告警信息
  return request({
    url: '/monitor/monitor/alerts/',
    method: 'post'
  })
}
