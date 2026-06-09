import Vue from 'vue'
import Router from 'vue-router'

Vue.use(Router)

/* Layout */
import Layout from '@/layout'

/**
 * Note: sub-menu only appear when route children.length >= 1
 * Detail see: https://panjiachen.github.io/vue-element-admin-site/guide/essentials/router-and-nav.html
 *
 * hidden: true                   if set true, item will not show in the sidebar(default is false)
 * alwaysShow: true               if set true, will always show the root menu
 *                                if not set alwaysShow, when item has more than one children route,
 *                                it will becomes nested mode, otherwise not show the root menu
 * redirect: noRedirect           if set noRedirect will no redirect in the breadcrumb
 * name:'router-name'             the name is used by <keep-alive> (must set!!!)
 * meta : {
    roles: ['admin','editor']    control the page roles (you can set multiple roles)
    title: 'title'               the name show in sidebar and breadcrumb (recommend set)
    icon: 'svg-name'/'el-icon-x' the icon show in the sidebar
    breadcrumb: false            if set false, the item will hidden in breadcrumb(default is true)
    activeMenu: '/example/list'  if set path, the sidebar will highlight the path you set
  }
 */

/**
 * constantRoutes
 * a base page that does not have permission requirements
 * all roles can be accessed
 */
export const constantRoutes = [
  {
    path: '/login',
    component: () => import('@/views/login/index'),
    hidden: true
  },

  {
    path: '/404',
    component: () => import('@/views/404'),
    hidden: true
  },

  {
    path: '/situation',
    component: () => import('@/views/situation/index2'),
    // hidden: true
  },

  {
    path: '/',
    component: Layout,
    redirect: '/dashboard',
    children: [{
      path: '/dashboard',
      name: 'Dashboard',
      component: () => import('@/views/dashboard/index'),
      meta: { title: '平台总览', icon: 'el-icon-s-home' ,roles: ['admin']}
    }]
  },

  {
    path: '/graphoverview',
    hidden: true,
    component: Layout,
    children: [{
      path: '/graphoverview',
      name: 'Graphoverview',
      component: () => import('@/views/graphoverview/index'),
      meta: { title: '图谱概览', icon: 'el-icon-view' ,roles: ['admin']}
    }]
  },

  {
    path: '/devicemanage',
    component: Layout,
    children: [{
      path: '/devicemanage',
      name: 'DeviceManage',
      component: () => import('@/views/deviceManage/index'),
      meta: { title: '节点详情', icon: 'el-icon-share' ,roles: ['admin']}
    }]
  },

  {
    path: '/appmanage',
    component: Layout,
    children: [{
      path: '/appmanage',
      name: 'AppManage',
      component: () => import('@/views/containerMange/index'),
      meta: { title: '应用管理', icon: 'el-icon-menu' ,roles: ['admin']}
    }]
  },

  {
    path: '/userInformation',
    component: Layout,
    children: [{
      path: '/userInformation',
      name: 'UserInformation',
      component: () => import('@/views/userInformation/index'),
      meta: { title: '用户信息管理', icon: 'el-icon-s-help' ,roles: ['user']}
    }]
  },

  {
    path: '/computeRegister',
    hidden: true,
    component: Layout,
    children: [{
      path: '/computeRegister',
      name: 'ComputeRegister',
      component: () => import('@/views/computeOffLoad/computeRegister/index'),
      meta: { title: '服务注册中心' , icon: 'el-icon-receiving' ,roles: ['user', 'admin']}
    }]
  },

  {
    path: '/computeManage',
    component: Layout,
    children: [{
      path: '/computeManage',
      name: 'ComputeManage',
      component: () => import('@/views/computeOffLoad/computeManage/index'),
      meta: { title: '计算任务管理' , icon: 'el-icon-s-unfold' ,roles: ['admin']}
    }]
  },

  {
    path: '/computeManage_user',
    component: Layout,
    children: [{
      path: '/computeManage_user',
      name: 'ComputeManage_user',
      component: () => import('@/views/computeOffLoad/computeManage_user/index'),
      meta: { title: '计算任务管理' , icon: 'el-icon-s-unfold' ,roles: ['user']}
    }]
  },

  {
    path: '/expansionandcontraction',
    hidden: true,
    component: Layout,
    children: [{
      path: '/expansionandcontraction',
      name: 'ExpansionAndContraction',
      component: () => import('@/views/expansionAndContraction/index'),
      meta: { title: '弹性扩缩容', icon: 'el-icon-s-help' ,roles: ['admin']}
    }]
  },
  

  {
    path: '/resourcemonitoring',
    component: Layout,
    children: [{
      path: '/resourcemonitoring',
      name: 'Resourcemonitoring',
      component: () => import('@/views/resourcemonitoring/index'),
      meta: { title: '资源监控', icon: 'el-icon-video-camera-solid' ,roles: ['admin']}
    }]
  },

  // {
  //   path: '/',
  //   component: Layout,
  //   children: [{
  //     path: '/monitorinformation',
  //     name: 'MonitorInformation',
  //     component: () => import('@/views/monitorInformation/index'),
  //     meta: { title: '监控中心', icon: 'el-icon-s-platform' }
  //   }]
  // },

  // {
  //   // path: '/',
  //   // component: Layout,
  //   // children: [{
  //     path: '/MirrorCenter',
  //     name: 'MirrorCenter',
  //     component: () => import('@/views/MirrorCenter/index'),
  //     meta: { title: '镜像中心', icon: 'el-icon-video-camera-solid' }
  //   // }]
  // },

  // 404 page must be placed at the end !!!
  { path: '*', redirect: '/404', hidden: true }
]

const createRouter = () => new Router({
  // mode: 'history', // require service support
  scrollBehavior: () => ({ y: 0 }),
  routes: constantRoutes
})

const router = createRouter()

// Detail see: https://github.com/vuejs/vue-router/issues/1234#issuecomment-357941465
export function resetRouter() {
  const newRouter = createRouter()
  router.matcher = newRouter.matcher // reset router
}

export default router
