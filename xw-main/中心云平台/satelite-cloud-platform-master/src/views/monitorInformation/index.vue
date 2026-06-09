<template>
  <div>
    
  </div>
</template>

<script>
export default {
  name: 'MonitorInformation',
  components: {},
  data() {
    return {}
  },
  created() {
    
  },
  mounted() { 
    this.jumpUrl('http://10.0.8.10:3000/');
  },
  methods: {
    // jumpToUrl() {
    //   window.location.href='www.baidu.com'
    // }
    // 点击方法 url为传入的第三方链接或网址 如'www.baidu.com' url前面不要加协议哦！
    jumpUrl(url){
      let path=window.location.protocol+'//'+url
      window.location.href=path
    },
  }
}
</script>

<style lang="less" scoped>
</style>