<template>
	<div class="home-preview">




		<!-- 商品推荐 -->
		<div id="animate_recommendtushuxinxi" class="recommend animate__animated">
			<div class="recommend_title_box">
				<span class="recommend_title">图书信息推荐</span>
				<span class="recommend_subhead">{{'tushuxinxi'.toUpperCase()}} RECOMMEND</span>
			</div>
			<div class="list list20 index-pv1">
				<div class="list-body">
					<div class="list-item" v-for="(item,index) in tushuxinxiRecommend" :key="index" @click="toDetail('tushuxinxiDetail', item)">
						<div class="img">
							<img v-if="preHttp(item.tupian)" :src="item.tupian.split(',')[0]" alt="" />
							<img v-else :src="baseUrl + (item.tupian?item.tupian.split(',')[0]:'')" alt="" />
						</div>
						<div class="infoBox">
							<div class="name">{{item.tushumingcheng}}</div>
							<div class="name">{{item.tushufenlei}}</div>
							<div class="time_item">
								<span class="icon iconfont icon-shijian21"></span>
								<span class="label">发布时间：</span>
								<span class="text">{{item.addtime}}</span>
							</div>
							<div class="publisher_item">
								<span class="icon iconfont icon-geren16"></span>
								<span class="label">发布人：</span>
								<span class="text">{{item.gongzuozhanghao}}</span>
							</div>
							<div class="like_item">
								<span class="icon iconfont icon-zan10"></span>
								<span class="label">点赞数：</span>
								<span class="text">{{item.thumbsupnum}}</span>
							</div>
							<div class="collect_item">
								<span class="icon iconfont icon-shoucang10"></span>
								<span class="label">收藏量：</span>
								<span class="text">{{item.storeupnum}}</span>
							</div>
						</div>
					</div>
				</div>
			</div>
			<div class="moreBtn" @click="moreBtn('tushuxinxi')">
				<span class="text">查看更多</span>
				<i class="icon iconfont icon-gengduo1"></i>
			</div>
		</div>
		<!-- 商品推荐 -->
		<!-- 商品推荐 -->
		<div id="animate_recommendshitangcaidan" class="recommend animate__animated">
			<div class="recommend_title_box">
				<span class="recommend_title">食堂菜单推荐</span>
				<span class="recommend_subhead">{{'shitangcaidan'.toUpperCase()}} RECOMMEND</span>
			</div>
			<div class="list list20 index-pv1">
				<div class="list-body">
					<div class="list-item" v-for="(item,index) in shitangcaidanRecommend" :key="index" @click="toDetail('shitangcaidanDetail', item)">
						<div class="img">
							<img v-if="preHttp(item.caipintupian)" :src="item.caipintupian.split(',')[0]" alt="" />
							<img v-else :src="baseUrl + (item.caipintupian?item.caipintupian.split(',')[0]:'')" alt="" />
						</div>
						<div class="infoBox">
							<div class="name">{{item.caipinmingcheng}}</div>
							<div class="name">{{item.caipinfenlei}}</div>
							<div class="price">￥{{item.price}}</div>
							<div class="time_item">
								<span class="icon iconfont icon-shijian21"></span>
								<span class="label">发布时间：</span>
								<span class="text">{{item.addtime}}</span>
							</div>
							<div class="collect_item">
								<span class="icon iconfont icon-shoucang10"></span>
								<span class="label">收藏量：</span>
								<span class="text">{{item.storeupnum}}</span>
							</div>
							<div class="view_item">
								<span class="icon iconfont icon-chakan9"></span>
								<span class="label">点击量：</span>
								<span class="text">{{item.clicknum}}</span>
							</div>
						</div>
					</div>
				</div>
			</div>
			<div class="moreBtn" @click="moreBtn('shitangcaidan')">
				<span class="text">查看更多</span>
				<i class="icon iconfont icon-gengduo1"></i>
			</div>
		</div>
		<!-- 商品推荐 -->
		<!-- 商品推荐 -->
		<div id="animate_recommendtiyujianshen" class="recommend animate__animated">
			<div class="recommend_title_box">
				<span class="recommend_title">体育健身推荐</span>
				<span class="recommend_subhead">{{'tiyujianshen'.toUpperCase()}} RECOMMEND</span>
			</div>
			<div class="list list20 index-pv1">
				<div class="list-body">
					<div class="list-item" v-for="(item,index) in tiyujianshenRecommend" :key="index" @click="toDetail('tiyujianshenDetail', item)">
						<div class="img">
							<img v-if="preHttp(item.xiangmutupian)" :src="item.xiangmutupian.split(',')[0]" alt="" />
							<img v-else :src="baseUrl + (item.xiangmutupian?item.xiangmutupian.split(',')[0]:'')" alt="" />
						</div>
						<div class="infoBox">
							<div class="name">{{item.xiangmumingcheng}}</div>
							<div class="time_item">
								<span class="icon iconfont icon-shijian21"></span>
								<span class="label">发布时间：</span>
								<span class="text">{{item.addtime}}</span>
							</div>
							<div class="publisher_item">
								<span class="icon iconfont icon-geren16"></span>
								<span class="label">发布人：</span>
								<span class="text">{{item.gongzuozhanghao}}</span>
							</div>
							<div class="collect_item">
								<span class="icon iconfont icon-shoucang10"></span>
								<span class="label">收藏量：</span>
								<span class="text">{{item.storeupnum}}</span>
							</div>
							<div class="view_item">
								<span class="icon iconfont icon-chakan9"></span>
								<span class="label">点击量：</span>
								<span class="text">{{item.clicknum}}</span>
							</div>
						</div>
					</div>
				</div>
			</div>
			<div class="moreBtn" @click="moreBtn('tiyujianshen')">
				<span class="text">查看更多</span>
				<i class="icon iconfont icon-gengduo1"></i>
			</div>
		</div>
		<!-- 商品推荐 -->
		<!-- 特价商品 -->
		<div id="animate_listgonggaoxinxi" class="lists animate__animated">
			<div class="list_title_box">
				<span class="list_title">公告信息展示</span>
				<span class="list_subhead">{{'gonggaoxinxi'.toUpperCase()}} SHOW</span>
			</div>
			<div v-if="gonggaoxinxiList.length" class="list list14 index-pv1">
				<div class="list-body-left">
					<img class="left-img" src="http://codegen.caihongy.cn/20230814/797fe92c8ce14417a09161c42381f9b3.jpg">
					<template v-for="item,index in gonggaoxinxiList">
						<template v-if="listIndex14gonggaoxinxi == index">
							<img class="left-img2" @click="toDetail('gonggaoxinxiDetail', item)" :name="item.id" v-if="preHttp(item.gonggaotupian)" :src="item.gonggaotupian.split(',')[0]" alt="" />
							<img class="left-img2" @click="toDetail('gonggaoxinxiDetail', item)" :name="item.id" v-else :src="baseUrl + (item.gonggaotupian?item.gonggaotupian.split(',')[0]:'')" alt="" />
						</template>
					</template>
				</div>
				<div class="list-body">
					<div v-for="(item,index) in gonggaoxinxiList" :key="index" class="list-item" @click="listClick14(index, 'gonggaoxinxi')" :name="item.id">
						<img v-if="preHttp(item.gonggaotupian)" :src="item.gonggaotupian.split(',')[0]" alt="" />
						<img v-else :src="baseUrl + (item.gonggaotupian?item.gonggaotupian.split(',')[0]:'')" alt="" />
						<div class="infoBox">
							<div class="name">{{item.gonggaobiaoti}}</div>
						</div>
					</div>
				</div>
			</div>
			<div class="moreBtn" @click="moreBtn('gonggaoxinxi')">
				<span class="text">查看更多</span>
				<i class="icon iconfont icon-gengduo1"></i>
			</div>
	

		</div>
		<!-- 特价商品 -->
	</div>
</template>

<script>
import 'animate.css'
import Swiper from "swiper";

	export default {
		//数据集合
		data() {
			return {
				baseUrl: '',
				newsList: [],
				tushuxinxiRecommend: [],
				shitangcaidanRecommend: [],
				tiyujianshenRecommend: [],

				gonggaoxinxiList: [],



				listIndex14gonggaoxinxi: 0,

			}
		},
		created() {
			this.baseUrl = this.$config.baseUrl;
			this.getList();
		},
		mounted() {
			window.addEventListener('scroll', this.handleScroll)
			setTimeout(()=>{
				this.handleScroll()
			},100)
			
			this.swiperChanges()
		},
		beforeDestroy() {
			window.removeEventListener('scroll', this.handleScroll)
		},
		//方法集合
		methods: {
			swiperChanges() {
				setTimeout(()=>{
				},750)
			},

			listClick14(index, name) {
				this['listIndex14' + name] = index
			},

			handleScroll() {
				let arr = [
					{id:'about',css:'animate__'},
					{id:'system',css:'animate__'},
					{id:'animate_recommendtushuxinxi',css:'animate__'},
					{id:'animate_recommendshitangcaidan',css:'animate__'},
					{id:'animate_recommendtiyujianshen',css:'animate__'},
					{id:'animate_listgonggaoxinxi',css:'animate__'},
				]
			
				for (let i in arr) {
					let doc = document.getElementById(arr[i].id)
					if (doc) {
						let top = doc.offsetTop
						let win_top = window.innerHeight + window.pageYOffset
						// console.log(top,win_top)
						if (win_top > top && doc.classList.value.indexOf(arr[i].css) < 0) {
							// console.log(doc)
							doc.classList.add(arr[i].css)
						}
					}
				}
			},
			preHttp(str) {
				return str && str.substr(0,4)=='http';
			},
			preHttp2(str) {
				return str && str.split(',w').length>1;
			},
			getList() {
				let autoSortUrl = "";
				let data = {}
				autoSortUrl = "tushuxinxi/autoSort";
				if(localStorage.getItem('frontToken')) {
					autoSortUrl = "tushuxinxi/autoSort2";
				}
				data = {
					page: 1,
					limit: 8,
				}
				this.$http.get(autoSortUrl, {params: data}).then(res => {
					if (res.data.code == 0) {
						this.tushuxinxiRecommend = res.data.data.list;
					}
				});
				autoSortUrl = "shitangcaidan/autoSort";
				if(localStorage.getItem('frontToken')) {
					autoSortUrl = "shitangcaidan/autoSort2";
				}
				data = {
					page: 1,
					limit: 8,
					onshelves: 1,
				}
				this.$http.get(autoSortUrl, {params: data}).then(res => {
					if (res.data.code == 0) {
						this.shitangcaidanRecommend = res.data.data.list;
					}
				});
				autoSortUrl = "tiyujianshen/autoSort";
				if(localStorage.getItem('frontToken')) {
					autoSortUrl = "tiyujianshen/autoSort2";
				}
				data = {
					page: 1,
					limit: 8,
				}
				this.$http.get(autoSortUrl, {params: data}).then(res => {
					if (res.data.code == 0) {
						this.tiyujianshenRecommend = res.data.data.list;
					}
				});
			
				data = {
					page: 1,
					limit: 6,
				}
				data['sort'] = 'fabushijian'
				data['order']= 'desc'

				this.$http.get('gonggaoxinxi/list', {params: data}).then(res => {
					if (res.data.code == 0) {
						this.gonggaoxinxiList = res.data.data.list;
					}
				});
			},
			toDetail(path, item) {
				this.$router.push({path: '/index/' + path, query: {id: item.id}});
			},
			moreBtn(path) {
				this.$router.push({path: '/index/' + path});
			}
		}
	}
</script>

<style rel="stylesheet/scss" lang="scss" scoped>
	.home-preview {
		padding: 0;
		margin: 0;
		flex-direction: column;
		display: flex;
		width: 100%;
		.recommend {
			padding: 40px calc(50% - 600px);
			margin: 0;
			background: url(http://codegen.caihongy.cn/20250206/4bc5fc8b2adf4dc2b6b47a852f8d93b2.png) no-repeat center / 100% 100%;
			width: 100%;
			position: relative;
			order: 3;
			.recommend_title_box {
				padding: 0;
				margin: 0 0 30px 0;
				background: url(http://codegen.caihongy.cn/20250206/913c65e0ee3248549258d770e7c33614.png) no-repeat center;
				width: 100%;
				line-height: 80px;
				text-align: center;
				.recommend_title {
					color: #fff;
					font-weight: 600;
					font-size: 22px;
				}
				.recommend_subhead {
					margin: 0 0 10px;
					color: #999;
					display: none;
					width: 100%;
					font-size: 20px;
					line-height: 1.5;
					text-align: center;
				}
			}
			.index-pv1 .animation-box {
				transform: rotate(0deg) scale(1) skew(0deg, 0deg) translate3d(0px, 0px, 0px);
				z-index: initial;
			}
			
			.index-pv1 .animation-box:hover {
				transform: rotate(0deg) scale(1) skew(0deg, 0deg) translate3d(0px, 10px, 0px);
				-webkit-perspective: 1000px;
				perspective: 1000px;
				transition: 0.3s;
				z-index: 1;
			}
			
			.index-pv1 .animation-box img {
				transform: rotate(0deg) scale(1) skew(0deg, 0deg) translate3d(0px, 0px, 0px);
			}
			
			.index-pv1 .animation-box img:hover {
				transform: rotate(0deg) scale(1) skew(0deg, 0deg) translate3d(0px, 0px, 0px);
				-webkit-perspective: 1000px;
				perspective: 1000px;
				transition: 0.3s;
			}
			.list20 {
				margin: 0 auto;
				overflow: hidden;
				background: none;
				width: 100%;
				clear: both;
				.list-body {
					margin: 0 auto;
					display: flex;
					width: 100%;
					justify-content: space-between;
					position: relative;
					flex-wrap: wrap;
					.list-item {
						border: 10px solid #fff;
						margin: 0 0 15px;
						z-index: 99;
						overflow: hidden;
						width: calc(25% - 10px);
						position: relative;
						height: 300px;
						.img {
							border: 10px solid #fff;
							width: 100%;
							height: 100%;
							img {
								object-fit: cover;
								width: 100%;
								height: 100%;
							}
						}
						.infoBox {
							padding: 10px 0px;
							bottom: -100%;
							display: flex;
							transition: all 0.5s;
							flex-wrap: wrap;
							flex-direction: column;
							left: 0px;
							background: rgba(255, 255, 255, .8);
							width: 100%;
							justify-content: center;
							align-items: center;
							position: absolute;
							text-align: center;
							.name {
								padding: 0px 10px;
								overflow: hidden;
								color: #fff;
								white-space: nowrap;
								display: block;
								font-size: 16px;
								text-overflow: ellipsis;
							}
							.price {
								padding: 0px 10px;
								color: #f00;
								font-size: 16px;
							}
							.time_item {
								padding: 0;
								.icon {
									margin: 0 2px 0 0;
									color: #fff;
									font-size: 12px;
									line-height: 1.5;
								}
								.label {
									color: #fff;
									font-size: 12px;
									line-height: 1.5;
								}
								.text {
									color: #fff;
									font-size: 12px;
									line-height: 1.5;
								}
							}
							.publisher_item {
								padding: 0;
								.icon {
									margin: 0 2px 0 0;
									color: #fff;
									font-size: 12px;
									line-height: 1.5;
								}
								.label {
									color: #fff;
									font-size: 12px;
									line-height: 1.5;
								}
								.text {
									color: #fff;
									font-size: 12px;
									line-height: 1.5;
								}
							}
							.like_item {
								padding: 0;
								.icon {
									margin: 0 2px 0 0;
									color: #fff;
									font-size: 12px;
									line-height: 1.5;
								}
								.label {
									color: #fff;
									font-size: 12px;
									line-height: 1.5;
								}
								.text {
									color: #fff;
									font-size: 12px;
									line-height: 1.5;
								}
							}
							.collect_item {
								padding: 0;
								.icon {
									margin: 0 2px 0 0;
									color: #fff;
									font-size: 12px;
									line-height: 1.5;
								}
								.label {
									color: #fff;
									font-size: 12px;
									line-height: 1.5;
								}
								.text {
									color: #fff;
									font-size: 12px;
									line-height: 1.5;
								}
							}
							.view_item {
								padding: 0;
								.icon {
									margin: 0 2px 0 0;
									color: #fff;
									font-size: 12px;
									line-height: 1.5;
								}
								.label {
									color: #fff;
									font-size: 12px;
									line-height: 1.5;
								}
								.text {
									color: #fff;
									font-size: 12px;
									line-height: 1.5;
								}
							}
						}
					}
					.list-item:hover {
						border: 10px solid #339933;
						.img {
							border: 10px solid #68bf68;
							img {
								transform: scale(0.96);
								transition: all 0.5s ease-out;
							}
						}
						.infoBox {
							bottom: 0px;
							background: rgba(0, 0, 0, .5);
							height: 100%;
						}
					}
				}
			}
			.moreBtn {
				border: 5px solid #56857A;
				cursor: pointer;
				margin: 20px auto 0;
				color: #56857A;
				background: #fff;
				display: block;
				width: 160px;
				line-height: 43px;
				text-align: center;
				.text {
					color: inherit;
					font-size: 12px;
				}
				.icon {
					color: inherit;
					font-size: 12px;
				}
			}
		}
		.lists {
			padding: 125px calc(50% - 600px);
			margin: 0;
			overflow: hidden;
			background: url(http://codegen.caihongy.cn/20250206/d31467423f6042a49685a0cdd7ad1599.png) no-repeat center / 100% 100%;
			width: 100%;
			position: relative;
			order: 4;
			height: 990px;
			.list_title_box {
				padding: 0;
				margin: 0 0 30px 0;
				background: url(http://codegen.caihongy.cn/20250206/a81e02b96be0420c8ac89333a8ef7c3e.png) no-repeat center;
				width: 100%;
				line-height: 80px;
				text-align: center;
				.list_title {
					color: #56857A;
					font-weight: 600;
					font-size: 24px;
				}
				.list_subhead {
					margin: 0 0 10px;
					color: #999;
					display: none;
					width: 100%;
					font-size: 20px;
					line-height: 1.5;
					text-align: center;
				}
			}
			.index-pv1 .animation-box {
				transform: rotate(0deg) scale(1) skew(0deg, 0deg) translate3d(0px, 0px, 0px);
				z-index: initial;
			}
			
			.index-pv1 .animation-box:hover {
				transform: rotate(0deg) scale(1) skew(0deg, 0deg) translate3d(0px, 0px, 0px);
				-webkit-perspective: 1000px;
				perspective: 1000px;
				transition: 0.3s;
				z-index: 1;
			}
			
			.index-pv1 .animation-box img {
				transform: rotate(0deg) scale(1) skew(0deg, 0deg) translate3d(0px, 0px, 0px);
			}
			
			.index-pv1 .animation-box img:hover {
				transform: rotate(0deg) scale(1) skew(0deg, 0deg) translate3d(0px, 0px, 0px);
				-webkit-perspective: 1000px;
				perspective: 1000px;
				transition: 0.3s;
			}
			.list14 {
				padding: 10px 10px 30px 10px;
				background: none;
				display: flex;
				width: 100%;
				justify-content: space-between;
				height: auto;
				.list-body-left {
					width: 480px;
					position: relative;
					height: auto;
					.left-img {
						object-fit: cover;
						display: block;
						width: 100% ;
						height: 535px;
					}
					.left-img2 {
						top: 70px;
						left: 96px;
						object-fit: cover;
						display: block;
						width: 88% ;
						position: absolute;
						height: 500px;
					}
				}
				.list-body {
					padding: 150px 10px 0 100px;
					display: flex;
					width: 700px;
					justify-content: space-between;
					flex-wrap: wrap;
					height: auto;
					.list-item {
						border: 1px solid rgba(62,160,235,.5);
						overflow: hidden;
						width: 31% ;
						position: relative;
						transition: all .3s;
						height: 180px;
						img {
							object-fit: cover;
							display: block;
							width: 100%;
							transition: all .3s;
							height: 100%;
						}
						.infoBox {
							flex-direction: column;
							top: 0;
							left: 0;
							background: rgba(62,160,235,.5);
							display: flex;
							width: 100%;
							justify-content: center;
							align-items: center;
							position: absolute;
							transition: all .3s;
							height: 100%;
							.name {
								padding: 0 10px;
								color: #fff;
								font-size: 18px;
								line-height: 32px;
							}
							.price {
								padding: 10px;
								color: #f00;
								font-size: 13px;
								line-height: 1.5;
							}
						}
					}
					.list-item:hover {
						border: 2px solid rgba(62,160,235,1);
						img {
							transform: scale(1.2);
						}
						.infoBox {
							opacity: 0;
						}
					}
				}
			}
			.moreBtn {
				border: 5px solid #fff;
				cursor: pointer;
				margin: 20px auto 0;
				color: #fff;
				background: #56857A;
				display: block;
				width: 160px;
				line-height: 43px;
				text-align: center;
				.text {
					color: inherit;
					font-size: 12px;
				}
				.icon {
					color: inherit;
					font-size: 12px;
				}
			}
		}
	}
</style>
