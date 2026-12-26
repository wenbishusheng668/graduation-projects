import Vue from 'vue';
//配置路由
import VueRouter from 'vue-router'
Vue.use(VueRouter);
//1.创建组件
import Index from '@/views/index'
import Home from '@/views/home'
import Login from '@/views/login'
import NotFound from '@/views/404'
import UpdatePassword from '@/views/update-password'
import pay from '@/views/pay'
import register from '@/views/register'
import center from '@/views/center'
	import shitangcaidan from '@/views/modules/shitangcaidan/list'
	import xuesheng from '@/views/modules/xuesheng/list'
	import gongzuorenyuan from '@/views/modules/gongzuorenyuan/list'
	import discusstiyujianshen from '@/views/modules/discusstiyujianshen/list'
	import tiyujianshen from '@/views/modules/tiyujianshen/list'
	import syslog from '@/views/modules/syslog/list'
	import caipinfenlei from '@/views/modules/caipinfenlei/list'
	import discusstushuxinxi from '@/views/modules/discusstushuxinxi/list'
	import yundongjilu from '@/views/modules/yundongjilu/list'
	import tushufenlei from '@/views/modules/tushufenlei/list'
	import discussshitangcaidan from '@/views/modules/discussshitangcaidan/list'
	import yuyuexiangmu from '@/views/modules/yuyuexiangmu/list'
	import shuidianjiaofei from '@/views/modules/shuidianjiaofei/list'
	import chargerecord from '@/views/modules/chargerecord/list'
	import tushujieyue from '@/views/modules/tushujieyue/list'
	import gonggaoleixing from '@/views/modules/gonggaoleixing/list'
	import orders from '@/views/modules/orders/list'
	import tushuguihai from '@/views/modules/tushuguihai/list'
	import gonggaoxinxi from '@/views/modules/gonggaoxinxi/list'
	import config from '@/views/modules/config/list'
	import zaixianjiaofei from '@/views/modules/zaixianjiaofei/list'
	import tushuxinxi from '@/views/modules/tushuxinxi/list'


//2.配置路由   注意：名字
export const routes = [{
	path: '/',
	name: '系统首页',
	component: Index,
	children: [{
		// 这里不设置值，是把main作为默认页面
		path: '/',
		name: '系统首页',
		component: Home,
		meta: {icon:'', title:'center', affix: true}
	}, {
		path: '/updatePassword',
		name: '修改密码',
		component: UpdatePassword,
		meta: {icon:'', title:'updatePassword'}
	}, {
		path: '/pay',
		name: '支付',
		component: pay,
		meta: {icon:'', title:'pay'}
	}, {
		path: '/center',
		name: '个人信息',
		component: center,
		meta: {icon:'', title:'center'}
	}
	,{
		path: '/shitangcaidan',
		name: '食堂菜单',
		component: shitangcaidan
	}
	,{
		path: '/xuesheng',
		name: '学生',
		component: xuesheng
	}
	,{
		path: '/gongzuorenyuan',
		name: '工作人员',
		component: gongzuorenyuan
	}
	,{
		path: '/discusstiyujianshen',
		name: '体育健身评论',
		component: discusstiyujianshen
	}
	,{
		path: '/tiyujianshen',
		name: '体育健身',
		component: tiyujianshen
	}
	,{
		path: '/syslog',
		name: '系统日志',
		component: syslog
	}
	,{
		path: '/caipinfenlei',
		name: '菜品分类',
		component: caipinfenlei
	}
	,{
		path: '/discusstushuxinxi',
		name: '图书信息评论',
		component: discusstushuxinxi
	}
	,{
		path: '/yundongjilu',
		name: '运动记录',
		component: yundongjilu
	}
	,{
		path: '/tushufenlei',
		name: '图书分类',
		component: tushufenlei
	}
	,{
		path: '/discussshitangcaidan',
		name: '食堂菜单评论',
		component: discussshitangcaidan
	}
	,{
		path: '/yuyuexiangmu',
		name: '预约项目',
		component: yuyuexiangmu
	}
	,{
		path: '/shuidianjiaofei',
		name: '水电缴费',
		component: shuidianjiaofei
	}
	,{
		path: '/chargerecord',
		name: '充值记录',
		component: chargerecord
	}
	,{
		path: '/tushujieyue',
		name: '图书借阅',
		component: tushujieyue
	}
	,{
		path: '/gonggaoleixing',
		name: '公告类型',
		component: gonggaoleixing
	}
	,{
		path: '/orders/:status',
		name: '订单管理',
		component: orders
	}
	,{
		path: '/tushuguihai',
		name: '图书归还',
		component: tushuguihai
	}
	,{
		path: '/gonggaoxinxi',
		name: '公告信息',
		component: gonggaoxinxi
	}
	,{
		path: '/config',
		name: '轮播图管理',
		component: config
	}
	,{
		path: '/zaixianjiaofei',
		name: '在线缴费',
		component: zaixianjiaofei
	}
	,{
		path: '/tushuxinxi',
		name: '图书信息',
		component: tushuxinxi
	}
	]
	},
	{
		path: '/login',
		name: 'login',
		component: Login,
		meta: {icon:'', title:'login'}
	},
	{
		path: '/register',
		name: 'register',
		component: register,
		meta: {icon:'', title:'register'}
	},
	{
		path: '*',
		component: NotFound
	}
]
//3.实例化VueRouter  注意：名字
const router = new VueRouter({
	mode: 'hash',
	/*hash模式改为history*/
	routes // （缩写）相当于 routes: routes
})
const originalPush = VueRouter.prototype.push
//修改原型对象中的push方法
VueRouter.prototype.push = function push(location) {
	return originalPush.call(this, location).catch(err => err)
}
export default router;
