// 这是资源监控页面的接口API文件
import request from '@/utils/request'

export function getCPUratio(data) { // 查询容器在时间段内的cpu使用率
  return request({
    url: '/monitor/monitor/RangeCpuUsage/',
    method: 'post',
    data
  })
}
export function getMemRatio(data) { // 查询容器在时间段内的内存使用率
    return request({
      url: '/monitor/monitor/RangeMemoryUsage/',
      method: 'post',
      data
    })
}
export function getReceiveRate(data) { // 查询容器在时间段内的接收速率
    return request({
      url: '/monitor/monitor/RangeReceiveRate/',
      method: 'post',
      data
    })
}
export function getTransmitRate(data) { // 查询容器在时间段内的发送速率
    return request({
      url: '/monitor/monitor/RangeTransmitRate/',
      method: 'post',
      data
    })
}
export function getCPUusage(data) { // 查询指定容器当前的cpu使用率 
    return request({
      url: '/monitor/monitor/CpuUsage/',
      method: 'post',
      data
    })
}
export function getMemoryUsage(data) { // 查询指定容器当前的内存使用率
    return request({
      url: '/monitor/monitor/MemoryUsage/',
      method: 'post',
      data
    })
}
export function getOne(data) { // 默认
  return request({
    url: '/pod/search/',
    method: 'post',
    data
  })
}