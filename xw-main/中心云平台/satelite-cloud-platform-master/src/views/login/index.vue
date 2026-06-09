<template>
  <div class="login-container">
    <div class="content-container">
      <div class="title-container">
        <div class="tip">你好，欢迎登录</div>
        <div class="title">资源管控软件</div>
      </div>
      <el-form
        ref="loginForm"
        :model="loginForm"
        :rules="loginRules"
        class="login-form"
        auto-complete="on"
        label-position="left"
      >
        <el-form-item prop="username">
          <span class="svg-container">
            <svg-icon icon-class="user" />
          </span>
          <el-input
            ref="username"
            v-model="loginForm.username"
            class="input-container"
            placeholder="请输入账号"
            name="username"
            type="text"
            tabindex="1"
            size="medium"
            auto-complete="on"
            clearable
          />
        </el-form-item>

        <el-form-item prop="password">
          <span class="svg-container">
            <svg-icon icon-class="password" />
          </span>
          <el-input
            :key="passwordType"
            ref="password"
            v-model="loginForm.password"
            class="input-container"
            :type="passwordType"
            placeholder="请输入密码"
            name="password"
            tabindex="2"
            size="medium"
            auto-complete="on"
            clearable
            show-password
            @keyup.enter.native="handleLogin"
          />
        </el-form-item>

        <el-form-item prop="scope">
          <span class="svg-container">
            <svg-icon icon-class="user" />
          </span>
          <el-select v-model="value" placeholder="" class="input-container">
            <el-option
              v-for="item in options"
              :key="item.value"
              :label="item.label"
              :value="item.value">
            </el-option>
          </el-select>
        </el-form-item>

        <el-button
          :loading="loading"
          class="btn-login"
          @click.native.prevent="handleLogin"
        >登录</el-button>
        <el-button
          :loading="loading"
          class="btn-register"
          @click.native.prevent="handleRegister"
        >注册</el-button>
      </el-form>
    </div>
  </div>
</template>

<script>
import { validUsername } from '@/utils/validate'

export default {
  name: 'Login',
  data() {
    const validateUsername = (rule, value, callback) => {
      if (0) {
        callback(new Error('Please enter the correct user name'))
      } else {
        callback()
      }
    }
    const validatePassword = (rule, value, callback) => {
      if (value.length < 3) {
        callback(new Error('The password can not be less than 3 digits'))
      } else {
        callback()
      }
    }
    return {
      options: [{
          value: 'admin',
          label: 'admin'
        }, {
          value: 'user',
          label: 'user'
        }],
      value: 'admin',
      loginForm: {
        username: 'root',
        password: '123456'
      },
      loginRules: {
        username: [{ required: true, trigger: 'blur', validator: validateUsername }],
        password: [{ required: true, trigger: 'blur', validator: validatePassword }]
      },
      loading: false,
      passwordType: 'password',
      redirect: undefined
    }
  },
  watch: {
    $route: {
      handler: function(route) {
        this.redirect = route.query && route.query.redirect
      },
      immediate: true
    }
  },
  methods: {
    showPwd() {
      if (this.passwordType === 'password') {
        this.passwordType = ''
      } else {
        this.passwordType = 'password'
      }
      this.$nextTick(() => {
        this.$refs.password.focus()
      })
    },
    handleLogin() {
      this.$refs.loginForm.validate(valid => {
        if (valid) {
          this.loading = true
          this.$store.dispatch('user/login', this.loginForm).then(() => {
            localStorage.setItem('userRole', this.value)//存储用户角色
            if(this.value=='admin'){
              this.$router.push({ 
                path: '/dashboard',
              })
            }else if(this.value=='user'){
              this.$router.push({ 
                path: '/userInformation' ,
              })
            }
            this.loading = false
          }).catch((err) => {
            // console.log(err);
            this.loading = false
          })
        } else {
          console.log('error submit!!')
          return false
        }
      })
    }
  }
}
</script>

<style lang="less">
.login-container {
  position: relative;
  width: 100%;
  height: 100%;
  background-image: url(../../assets/login/background.png);
  background-size: 100% 100%;

  .content-container{
    width: 700px;
    height: 500px;
    position: absolute;
    top: 180px;
    right: 300px;

    .title-container {
      
      .tip {
        font-size: 20px;
        color: #fff;
        line-height: 20px;
        text-align: center;
        margin-bottom: 15px;
      }
      .title {
        font-size: 50px;
        font-family: PingFangSC-Semibold, PingFang SC;
        font-weight: 600;
        color: #009FFF;
        line-height: 60px;
        text-align: center;
        margin-bottom: 30px;
        letter-spacing: 2px;
      }
    }

    .login-form {
      padding-top: 40px;
      margin-left: 100px;
      width: 500px;
      height: 300px;
      background-image: url(../../assets/login/border.png);
      background-size: 100% 100%;

      .svg-container{
        font-size: 20px;
        float: left;
        margin-left: 20px;
        margin-right: 20px;
        color: #009FFF;
      }

      .input-container{
        width: 400px;
        line-height: 45px;
      }

      .btn-login{
        margin-top: 0px;
        width: 180px;
        margin-left: 65px;
        background-color: transparent;
        color: #fff;
      }

      .btn-register{
        width: 180px;
        margin-left: 30px;
        background-color: transparent;
        color: #fff;
      }
    }
  }
}
</style>
