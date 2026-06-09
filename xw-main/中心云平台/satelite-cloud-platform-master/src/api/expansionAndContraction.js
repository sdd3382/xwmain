import request from '@/utils/request'

export function getSVCcpu(data) { // 查询容器在时间段内的cpu使用率
    return request({
      url: '/monitor/monitor/SVCCPUUsage/',
      method: 'post',
      data
    })
  }

  export function getMem(data) { // 查询容器在时间段内的内存使用率
    return request({
      url: '/monitor/monitor/SVCMemsage/',
      method: 'post',
      data
    })
  }

  export function postopen(data) { 
    return request({
      url: '/scaling/open/',
      method: 'post',
      data
    })
  }

  export function getlist(data) { 
    return request({
      url: '/scaling/list/',
      method: 'post',
      data
    })
  }

  export function closeConfiguration(data) { 
    return request({
      url: '/scaling/close/',
      method: 'post',
      data
    })
  }