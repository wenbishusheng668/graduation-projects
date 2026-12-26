import VueRouter from 'vue-router'
//引入组件
import Index from '../pages'
import Home from '../pages/home/home'
import Login from '../pages/login/login'
import Register from '../pages/register/register'
import Center from '../pages/center/center'
import Storeup from '../pages/storeup/list'
import AddrList from '../pages/shop-address/list'
import AddrAdd from '../pages/shop-address/addOrUpdate'
import Order from '../pages/shop-order/list'
import OrderConfirm from '../pages/shop-order/confirm'
import Cart from '../pages/shop-cart/list'
import payList from '../pages/pay'

import xueshengList from '../pages/xuesheng/list'
import xueshengDetail from '../pages/xuesheng/detail'
import xueshengAdd from '../pages/xuesheng/add'
import gongzuorenyuanList from '../pages/gongzuorenyuan/list'
import gongzuorenyuanDetail from '../pages/gongzuorenyuan/detail'
import gongzuorenyuanAdd from '../pages/gongzuorenyuan/add'
import tushufenleiList from '../pages/tushufenlei/list'
import tushufenleiDetail from '../pages/tushufenlei/detail'
import tushufenleiAdd from '../pages/tushufenlei/add'
import caipinfenleiList from '../pages/caipinfenlei/list'
import caipinfenleiDetail from '../pages/caipinfenlei/detail'
import caipinfenleiAdd from '../pages/caipinfenlei/add'
import gonggaoleixingList from '../pages/gonggaoleixing/list'
import gonggaoleixingDetail from '../pages/gonggaoleixing/detail'
import gonggaoleixingAdd from '../pages/gonggaoleixing/add'
import tushuxinxiList from '../pages/tushuxinxi/list'
import tushuxinxiDetail from '../pages/tushuxinxi/detail'
import tushuxinxiAdd from '../pages/tushuxinxi/add'
import tushujieyueList from '../pages/tushujieyue/list'
import tushujieyueDetail from '../pages/tushujieyue/detail'
import tushujieyueAdd from '../pages/tushujieyue/add'
import tushuguihaiList from '../pages/tushuguihai/list'
import tushuguihaiDetail from '../pages/tushuguihai/detail'
import tushuguihaiAdd from '../pages/tushuguihai/add'
import shitangcaidanList from '../pages/shitangcaidan/list'
import shitangcaidanDetail from '../pages/shitangcaidan/detail'
import shitangcaidanAdd from '../pages/shitangcaidan/add'
import tiyujianshenList from '../pages/tiyujianshen/list'
import tiyujianshenDetail from '../pages/tiyujianshen/detail'
import tiyujianshenAdd from '../pages/tiyujianshen/add'
import yuyuexiangmuList from '../pages/yuyuexiangmu/list'
import yuyuexiangmuDetail from '../pages/yuyuexiangmu/detail'
import yuyuexiangmuAdd from '../pages/yuyuexiangmu/add'
import yundongjiluList from '../pages/yundongjilu/list'
import yundongjiluDetail from '../pages/yundongjilu/detail'
import yundongjiluAdd from '../pages/yundongjilu/add'
import shuidianjiaofeiList from '../pages/shuidianjiaofei/list'
import shuidianjiaofeiDetail from '../pages/shuidianjiaofei/detail'
import shuidianjiaofeiAdd from '../pages/shuidianjiaofei/add'
import zaixianjiaofeiList from '../pages/zaixianjiaofei/list'
import zaixianjiaofeiDetail from '../pages/zaixianjiaofei/detail'
import zaixianjiaofeiAdd from '../pages/zaixianjiaofei/add'
import gonggaoxinxiList from '../pages/gonggaoxinxi/list'
import gonggaoxinxiDetail from '../pages/gonggaoxinxi/detail'
import gonggaoxinxiAdd from '../pages/gonggaoxinxi/add'
import syslogList from '../pages/syslog/list'
import syslogDetail from '../pages/syslog/detail'
import syslogAdd from '../pages/syslog/add'
import chargerecordList from '../pages/chargerecord/list'
import chargerecordDetail from '../pages/chargerecord/detail'
import chargerecordAdd from '../pages/chargerecord/add'
import discusstushuxinxiList from '../pages/discusstushuxinxi/list'
import discusstushuxinxiDetail from '../pages/discusstushuxinxi/detail'
import discusstushuxinxiAdd from '../pages/discusstushuxinxi/add'
import discussshitangcaidanList from '../pages/discussshitangcaidan/list'
import discussshitangcaidanDetail from '../pages/discussshitangcaidan/detail'
import discussshitangcaidanAdd from '../pages/discussshitangcaidan/add'
import discusstiyujianshenList from '../pages/discusstiyujianshen/list'
import discusstiyujianshenDetail from '../pages/discusstiyujianshen/detail'
import discusstiyujianshenAdd from '../pages/discusstiyujianshen/add'

const originalPush = VueRouter.prototype.push
VueRouter.prototype.push = function push(location) {
	return originalPush.call(this, location).catch(err => err)
}

//配置路由
export default new VueRouter({
	routes:[
		{
      path: '/',
      redirect: '/index/home'
    },
		{
			path: '/index',
			component: Index,
			children:[
				{
					path: 'home',
					component: Home
				},
				{
					path: 'center',
					component: Center,
				},
				{
					path: 'pay',
					component: payList,
				},
				{
					path: 'storeup',
					component: Storeup
				},
                {
                    path: 'shop-address/list',
                    component: AddrList
                },
                {
                    path: 'shop-address/addOrUpdate',
                    component: AddrAdd
                },
				{
					path: 'shop-order/order',
					component: Order
				},
				{
					path: 'cart',
					component: Cart
				},
				{
					path: 'shop-order/orderConfirm',
					component: OrderConfirm
				},
				{
					path: 'xuesheng',
					component: xueshengList
				},
				{
					path: 'xueshengDetail',
					component: xueshengDetail
				},
				{
					path: 'xueshengAdd',
					component: xueshengAdd
				},
				{
					path: 'gongzuorenyuan',
					component: gongzuorenyuanList
				},
				{
					path: 'gongzuorenyuanDetail',
					component: gongzuorenyuanDetail
				},
				{
					path: 'gongzuorenyuanAdd',
					component: gongzuorenyuanAdd
				},
				{
					path: 'tushufenlei',
					component: tushufenleiList
				},
				{
					path: 'tushufenleiDetail',
					component: tushufenleiDetail
				},
				{
					path: 'tushufenleiAdd',
					component: tushufenleiAdd
				},
				{
					path: 'caipinfenlei',
					component: caipinfenleiList
				},
				{
					path: 'caipinfenleiDetail',
					component: caipinfenleiDetail
				},
				{
					path: 'caipinfenleiAdd',
					component: caipinfenleiAdd
				},
				{
					path: 'gonggaoleixing',
					component: gonggaoleixingList
				},
				{
					path: 'gonggaoleixingDetail',
					component: gonggaoleixingDetail
				},
				{
					path: 'gonggaoleixingAdd',
					component: gonggaoleixingAdd
				},
				{
					path: 'tushuxinxi',
					component: tushuxinxiList
				},
				{
					path: 'tushuxinxiDetail',
					component: tushuxinxiDetail
				},
				{
					path: 'tushuxinxiAdd',
					component: tushuxinxiAdd
				},
				{
					path: 'tushujieyue',
					component: tushujieyueList
				},
				{
					path: 'tushujieyueDetail',
					component: tushujieyueDetail
				},
				{
					path: 'tushujieyueAdd',
					component: tushujieyueAdd
				},
				{
					path: 'tushuguihai',
					component: tushuguihaiList
				},
				{
					path: 'tushuguihaiDetail',
					component: tushuguihaiDetail
				},
				{
					path: 'tushuguihaiAdd',
					component: tushuguihaiAdd
				},
				{
					path: 'shitangcaidan',
					component: shitangcaidanList
				},
				{
					path: 'shitangcaidanDetail',
					component: shitangcaidanDetail
				},
				{
					path: 'shitangcaidanAdd',
					component: shitangcaidanAdd
				},
				{
					path: 'tiyujianshen',
					component: tiyujianshenList
				},
				{
					path: 'tiyujianshenDetail',
					component: tiyujianshenDetail
				},
				{
					path: 'tiyujianshenAdd',
					component: tiyujianshenAdd
				},
				{
					path: 'yuyuexiangmu',
					component: yuyuexiangmuList
				},
				{
					path: 'yuyuexiangmuDetail',
					component: yuyuexiangmuDetail
				},
				{
					path: 'yuyuexiangmuAdd',
					component: yuyuexiangmuAdd
				},
				{
					path: 'yundongjilu',
					component: yundongjiluList
				},
				{
					path: 'yundongjiluDetail',
					component: yundongjiluDetail
				},
				{
					path: 'yundongjiluAdd',
					component: yundongjiluAdd
				},
				{
					path: 'shuidianjiaofei',
					component: shuidianjiaofeiList
				},
				{
					path: 'shuidianjiaofeiDetail',
					component: shuidianjiaofeiDetail
				},
				{
					path: 'shuidianjiaofeiAdd',
					component: shuidianjiaofeiAdd
				},
				{
					path: 'zaixianjiaofei',
					component: zaixianjiaofeiList
				},
				{
					path: 'zaixianjiaofeiDetail',
					component: zaixianjiaofeiDetail
				},
				{
					path: 'zaixianjiaofeiAdd',
					component: zaixianjiaofeiAdd
				},
				{
					path: 'gonggaoxinxi',
					component: gonggaoxinxiList
				},
				{
					path: 'gonggaoxinxiDetail',
					component: gonggaoxinxiDetail
				},
				{
					path: 'gonggaoxinxiAdd',
					component: gonggaoxinxiAdd
				},
				{
					path: 'syslog',
					component: syslogList
				},
				{
					path: 'syslogDetail',
					component: syslogDetail
				},
				{
					path: 'syslogAdd',
					component: syslogAdd
				},
				{
					path: 'chargerecord',
					component: chargerecordList
				},
				{
					path: 'chargerecordDetail',
					component: chargerecordDetail
				},
				{
					path: 'chargerecordAdd',
					component: chargerecordAdd
				},
				{
					path: 'discusstushuxinxi',
					component: discusstushuxinxiList
				},
				{
					path: 'discusstushuxinxiDetail',
					component: discusstushuxinxiDetail
				},
				{
					path: 'discusstushuxinxiAdd',
					component: discusstushuxinxiAdd
				},
				{
					path: 'discussshitangcaidan',
					component: discussshitangcaidanList
				},
				{
					path: 'discussshitangcaidanDetail',
					component: discussshitangcaidanDetail
				},
				{
					path: 'discussshitangcaidanAdd',
					component: discussshitangcaidanAdd
				},
				{
					path: 'discusstiyujianshen',
					component: discusstiyujianshenList
				},
				{
					path: 'discusstiyujianshenDetail',
					component: discusstiyujianshenDetail
				},
				{
					path: 'discusstiyujianshenAdd',
					component: discusstiyujianshenAdd
				},
			]
		},
		{
			path: '/login',
			component: Login
		},
		{
			path: '/register',
			component: Register
		},
	]
})
