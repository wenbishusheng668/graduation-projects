<template>
	<div class="home-preview">



		<!-- 关于我们 -->
		<div id="about" class="animate__animated">
			<div class="about_item">
				<div class="about_title_box">
					<div class="about_title">{{aboutUsDetail.title}}</div>
					<div class="about_subtitle">{{aboutUsDetail.subtitle}}</div>
				</div>
				<div class="about_img">
					<img :src="baseUrl + aboutUsDetail.picture1">
					<img :src="baseUrl + aboutUsDetail.picture2">
					<img :src="baseUrl + aboutUsDetail.picture3">
				</div>
				<div class="about_content ql-snow ql-editor" v-html="aboutUsDetail.content"></div>
				<div class="about_idea1" />
				<div class="about_idea2" />
				<div class="about_idea3" />
				<div class="about_idea4" />
				<div class="about_more" @click="toDetail('aboutusDetail',aboutUsDetail)">
					<span>查看更多</span>
					<span class="icon iconfont icon-jinru"></span>
				</div>
			</div>
		</div>
		<!-- 关于我们 -->

		<!-- 系统简介 -->
		<div id="system" class="animate__animated">
			<div class="system_item">
				<div class="system_title_box">
					<div class="system_title">{{systemIntroductionDetail.title}}</div>
					<div class="system_subtitle">{{systemIntroductionDetail.subtitle}}</div>
				</div>
				<div class="system_img">
					<img :src="baseUrl + systemIntroductionDetail.picture1">
					<img :src="baseUrl + systemIntroductionDetail.picture2">
					<img :src="baseUrl + systemIntroductionDetail.picture3">
				</div>
				<div class="system_content ql-snow ql-editor" v-html="systemIntroductionDetail.content"></div>
				<div class="system_idea1" />
				<div class="system_idea2" />
				<div class="system_idea3" />
				<div class="system_idea4" />
				<div class="system_more" @click="toDetail('systemintroDetail',systemIntroductionDetail)">
					<span>查看更多</span>
					<span class="icon iconfont icon-jinru"></span>
				</div>
			</div>
		</div>
		<!-- 系统简介 -->
		<!-- 新闻资讯 -->
		<div id="animate_newsnews" class="news animate__animated">
			<div class="news_title_box">
				<span class="news_title">公告资讯</span>
				<span class="news_subhead">{{'news'.toUpperCase()}}</span>
			</div>
			<div v-if="newsList.length" class="list list13 index-pv1">
				<div class="top">
					<div class="left">
						<template v-for="(item,index) in newsList">
							<div v-if="index < 3" @click="toDetail('newsDetail', item)" class="list-item animation-box">
								<div class="name">{{item.title}}</div>
								<div class="desc">{{item.introduction}}</div>
								<div class="time_item">
									<span class="icon iconfont icon-shijian21"></span>
									<span class="label">发布时间：</span>
									<span class="text">{{item.addtime.split(' ')[0]}}</span>
								</div>
								<div class="publisher_item">
									<span class="icon iconfont icon-geren16"></span>
									<span class="label">发布人：</span>
									<span class="text">{{item.name}}</span>
								</div>
								<div class="like_item">
									<span class="icon iconfont icon-zan10"></span>
									<span class="label">点赞：</span>
									<span class="text">{{item.thumbsupnum}}</span>
								</div>
								<div class="collect_item">
									<span class="icon iconfont icon-shoucang10"></span>
									<span class="label">收藏：</span>
									<span class="text">{{item.storeupnum}}</span>
								</div>
								<div class="view_item">
									<span class="icon iconfont icon-chakan2"></span>
									<span class="label">浏览次数：</span>
									<span class="text">{{item.clicknum}}</span>
								</div>
							</div>
						</template>
					</div>
					<div class="news-swiper13">
						<div v-if="newsList.length > 3" class="swiper-container newsSwiper13 new-list-13news">
							<div class="swiper-wrapper">
								<template v-for="(item,index) in newsList">
									<div v-if="index > 2 && index < 6" class="swiper-slide">
										<div class="list-item" @click="toDetail('newsDetail', item)">
											<img :src="baseUrl + item.picture">
											<div class="infoBox">
												<div class="name">{{item.title}}</div>
											</div>
										</div>
									</div>
								</template>
							</div>
							<!-- Add Pagination -->
							<div class="swiper-pagination"></div>
						</div>
					</div>
				</div>
				<div class="bottom" v-if="newsList.length > 6">
					<template v-for="(item,index) in newsList">
						<div v-if="index > 5" @click="toDetail('newsDetail', item)" class="list-item animation-box">
							<img :src="baseUrl + item.picture">
							<div class="name">{{item.title}}</div>
							<div class="desc">{{item.introduction}}</div>
							<div class="time_item">
								<span class="icon iconfont icon-shijian21"></span>
								<span class="label">发布时间：</span>
								<span class="text">{{item.addtime.split(' ')[0]}}</span>
							</div>
							<div class="publisher_item">
								<span class="icon iconfont icon-geren16"></span>
								<span class="label">发布人：</span>
								<span class="text">{{item.name}}</span>
							</div>
							<div class="like_item">
								<span class="icon iconfont icon-zan10"></span>
								<span class="label">点赞：</span>
								<span class="text">{{item.thumbsupnum}}</span>
							</div>
							<div class="collect_item">
								<span class="icon iconfont icon-shoucang10"></span>
								<span class="label">收藏：</span>
								<span class="text">{{item.storeupnum}}</span>
							</div>
							<div class="view_item">
								<span class="icon iconfont icon-chakan2"></span>
								<span class="label">浏览次数：</span>
								<span class="text">{{item.clicknum}}</span>
							</div>
						</div>
					</template>
				</div>
			</div>
			<div class="moreBtn" @click="moreBtn('news')">
				<span class="text">查看更多</span>
				<i class="icon iconfont icon-jinru"></i>
			</div>
		</div>
		<!-- 新闻资讯 -->
		<!-- 商品推荐 -->
		<div id="animate_recommendjiudiankefang" class="recommend animate__animated">
			<div class="recommend_title_box">
				<span class="recommend_title">酒店客房推荐</span>
				<span class="recommend_subhead">{{'jiudiankefang'.toUpperCase()}} RECOMMEND</span>
			</div>
			<div v-if="jiudiankefangRecommend.length" class="list list16 index-pv1">
				<div v-for="item,index in jiudiankefangRecommend" :key="index"  @click="toDetail('jiudiankefangDetail', item)" class="list-item animation-box">
					<div class="img">
						<img v-if="preHttp(item.kefangtupian)" :src="item.kefangtupian.split(',')[0]" alt="" />
						<img v-else :src="baseUrl + (item.kefangtupian?item.kefangtupian.split(',')[0]:'')" alt="" />
					</div>
					<div class="infoBox">
						<div class="info-left">
							<div class="name">{{item.jiudianmingcheng}}</div>
							<div class="time_item">
								<span class="icon iconfont icon-shijian21"></span>
								<span class="label">发布时间：</span>
								<span class="text">{{item.addtime.split(' ')[0]}}</span>
							</div>
							<div class="like_item">
								<span class="icon iconfont icon-zan10"></span>
								<span class="label">点赞：</span>
								<span class="text">{{item.thumbsupnum}}</span>
							</div>
							<div class="collect_item">
								<span class="icon iconfont icon-shoucang10"></span>
								<span class="label">收藏：</span>
								<span class="text">{{item.storeupnum}}</span>
							</div>
							<div class="view_item">
								<span class="icon iconfont icon-chakan9"></span>
								<span class="label">浏览次数：</span>
								<span class="text">{{item.clicknum}}</span>
							</div>
						</div>
						<div class="desc ql-snow ql-editor" v-html="item.xiangqing"></div>
					</div>
				</div>
			</div>
			<div class="moreBtn" @click="moreBtn('jiudiankefang')">
				<span class="text">查看更多</span>
				<i class="icon iconfont icon-jinru"></i>
			</div>
		</div>
		<!-- 商品推荐 -->
		<!-- 特价商品 -->
		<div id="animate_listjiudiankefang" class="lists animate__animated">
			<div class="list_title_box">
				<span class="list_title">酒店客房展示</span>
				<span class="list_subhead">{{'jiudiankefang'.toUpperCase()}} SHOW</span>
			</div>
			<div v-if="jiudiankefangList.length" class="list list16 index-pv1">
				<div v-for="item,index in jiudiankefangList" :key="index"  @click="toDetail('jiudiankefangDetail', item)" class="list-item animation-box">
					<div class="img">
						<img v-if="preHttp(item.kefangtupian)" :src="item.kefangtupian.split(',')[0]" alt="" />
						<img v-else :src="baseUrl + (item.kefangtupian?item.kefangtupian.split(',')[0]:'')" alt="" />
					</div>
					<div class="infoBox">
						<div class="info-left">
							<div class="name">{{item.jiudianmingcheng}}</div>
							<div class="time_item">
								<span class="icon iconfont icon-shijian21"></span>
								<span class="label">发布时间：</span>
								<span class="text">{{item.addtime.split(' ')[0]}}</span>
							</div>
							<div class="like_item">
								<span class="icon iconfont icon-zan10"></span>
								<span class="label">点赞：</span>
								<span class="text">{{item.thumbsupnum}}</span>
							</div>
							<div class="collect_item">
								<span class="icon iconfont icon-shoucang10"></span>
								<span class="label">收藏：</span>
								<span class="text">{{item.storeupnum}}</span>
							</div>
							<div class="view_item">
								<span class="icon iconfont icon-chakan2"></span>
								<span class="label">浏览次数：</span>
								<span class="text">{{item.clicknum}}</span>
							</div>
						</div>
						<div class="desc ql-snow ql-editor" v-html="item.xiangqing"></div>
					</div>
				</div>
			</div>
			<div class="moreBtn" @click="moreBtn('jiudiankefang')">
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
				aboutUsDetail: {},
				systemIntroductionDetail: {},
				newsList: [],
				jiudiankefangRecommend: [],

				jiudiankefangList: [],

				newListSwiper13news: null,



			}
		},
		created() {
			this.baseUrl = this.$config.baseUrl;
			this.getNewsList();
			this.getAboutUs();
			this.getSystemIntroduction();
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
				if (this['newListSwiper13news']) this['newListSwiper13news'].destroy()
				setTimeout(()=>{
					this['newListSwiper13news'] = new Swiper(".new-list-13news", {"autoplay":{"delay":2500,"disableOnInteraction":false},"pagination":{"el":".swiper-pagination","clickable":true},"effect":"fade"})
				},750)
			},


			handleScroll() {
				let arr = [
					{id:'about',css:'animate__fadeInUp'},
					{id:'system',css:'animate__fadeInUp'},
					{id:'animate_recommendjiudiankefang',css:'animate__fadeInUp'},
					{id:'animate_listjiudiankefang',css:'animate__fadeInUp'},
					{id:'animate_newsnews',css:'animate__fadeInUp'},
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
			getAboutUs() {
				this.$http.get('aboutus/detail/1', {}).then(res => {
					if(res.data.code == 0) {
						this.aboutUsDetail = res.data.data;
					}
				})
			},
			getSystemIntroduction() {
				this.$http.get('systemintro/detail/1', {}).then(res => {
					if(res.data.code == 0) {
						this.systemIntroductionDetail = res.data.data;
					}
				})
			},
			getNewsList() {
				let data = {
					page: 1,
					limit: 8,
					sort: 'addtime',
					order: 'desc'
				}
				this.$http.get('news/list', {params: data}).then(res => {
					if (res.data.code == 0) {
						this.newsList = res.data.data.list;
					
					}
				});
			},
			getList() {
				let autoSortUrl = "";
				let data = {}
				autoSortUrl = "jiudiankefang/autoSort";
				if(localStorage.getItem('frontToken')) {
					autoSortUrl = "jiudiankefang/autoSort2";
				}
				data = {
					page: 1,
					limit: 5,
				}
				this.$http.get(autoSortUrl, {params: data}).then(res => {
					if (res.data.code == 0) {
						this.jiudiankefangRecommend = res.data.data.list;
					}
				});
			
				data = {
					page: 1,
					limit: 4,
				}

				this.$http.get('jiudiankefang/list', {params: data}).then(res => {
					if (res.data.code == 0) {
						this.jiudiankefangList = res.data.data.list;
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
		margin: 0px auto;
		flex-direction: column;
		background: none;
		display: flex;
		width: 100%;
		#about {
			padding: 50px 0 50px;
			margin: 0;
			background: url(http://codegen.caihongy.cn/20241118/2753bb7bde464535bfb0ee60f3539883.jpg) no-repeat left bottom / cover;
			width: 100%;
			height: auto;
			order: 1;
			.about_item {
				padding: 0;
				margin: 0px auto;
				z-index: 9;
				overflow: hidden;
				background: none;
				display: flex;
				width: 80%;
				justify-content: space-between;
				position: relative;
				flex-wrap: wrap;
				.about_title_box {
					padding: 0px;
					margin: 0 0 20px;
					flex-direction: column;
					background: none;
					display: flex;
					width: 100%;
					justify-content: flex-start;
					align-items: flex-start;
					position: absolute;
					text-align: left;
					.about_title {
						margin: 0 10px 0 0;
						color: #333;
						background: none;
						font-weight: 600;
						width: auto;
						font-size: 26px;
						line-height: 40px;
						text-align: center;
					}
					.about_subtitle {
						margin: 0;
						color: #999;
						width: auto;
						font-size: 18px;
						line-height: 40px;
						text-align: center;
					}
				}
				.about_img {
					padding: 10px;
					margin: 0;
					background: #fff;
					display: flex;
					width: 48%;
					flex-wrap: wrap;
					height: auto;
					order: 1;
					img:nth-child(1) {
						margin: 0;
						object-fit: cover;
						display: block;
						width: 100%;
						height: 600px;
					}
					img:nth-child(2) {
						margin: 0 10px;
						flex: 1;
						object-fit: cover;
						display: none;
						height: 120px;
					}
					img:nth-child(3) {
						margin: 0 10px;
						flex: 1;
						object-fit: cover;
						display: none;
						height: 120px;
					}
				}
				.about_content {
					padding: 0;
					margin: 100px 0 0;
					overflow: hidden;
					color: #333;
					background: none;
					width: 48%;
					font-size: 16px;
					line-height: 30px;
					height: 520px;
				}
				.about_idea1 {
					z-index: -1;
					top: 0;
					background: #d10602;
					display: none;
					width: 50%;
					position: absolute;
					right: 0;
					height: 400px;
				}
				.about_idea2 {
					background: url(http://codegen.caihongy.cn/20201114/7856ba26477849ea828f481fa2773a95.jpg) 0% 0% / cover no-repeat;
					display: none;
					width: 285px;
					height: 100px;
				}
				.about_idea3 {
					background: url(http://codegen.caihongy.cn/20201114/7856ba26477849ea828f481fa2773a95.jpg) 0% 0% / cover no-repeat;
					display: none;
					width: 285px;
					height: 100px;
				}
				.about_idea4 {
					background: url(http://codegen.caihongy.cn/20201114/7856ba26477849ea828f481fa2773a95.jpg) 0% 0% / cover no-repeat;
					display: none;
					width: 285px;
					height: 100px;
				}
				.about_more {
					border: 1px solid #eee;
					padding: 0 20px;
					margin: 0;
					display: flex;
					line-height: 32px;
					right: 52%;
					animation: fadeInUp 1s linear;
					top: 20px;
					background: #fff;
					width: auto;
					position: absolute;
					text-align: right;
					order: 5;
					span:nth-child(1) {
						color: #333;
						font-size: 15px;
					}
					span:nth-child(2) {
						color: #333;
						font-size: 15px;
					}
				}
				.about_more:hover {
					cursor: pointer;
					opacity: 1;
				}
			}
		}
		#system {
			padding: 60px 0;
			margin: 0;
			background: url(http://codegen.caihongy.cn/20241118/666bdbcd87de48cc8681fc7c3ab8c447.jpg) no-repeat center top / cover,#fff;
			width: 100%;
			height: auto;
			order: 5;
			.system_item {
				margin: 0 auto;
				background: none;
				display: block;
				width: 80%;
				position: relative;
				flex-wrap: wrap;
				height: 480px;
				.system_title_box {
					padding: 0;
					margin: 0;
					top: 40px;
					left: 340px;
					background: none;
					width: 100%;
					position: absolute;
					text-align: left;
					height: 40px;
					.system_title {
						z-index: 999;
						color: #333;
						font-weight: 600;
						width: 100%;
						font-size: 26px;
						position: inherit;
					}
					.system_subtitle {
						color: #999;
						display: none;
						font-size: 24px;
					}
				}
				.system_img {
					padding: 0;
					margin: 0;
					background: none;
					display: flex;
					width: auto;
					float: right;
					flex-wrap: wrap;
					height: 100%;
					img:nth-child(1) {
						padding: 10px;
						margin: 0;
						top: 0;
						left: 0;
						object-fit: cover;
						display: block;
						width: 300px;
						position: absolute;
						height: 245px;
						animation: fadeInUp 1s linear;
					}
					img:nth-child(2) {
						padding: 10px;
						margin: 0;
						top: 235px;
						left: 0;
						object-fit: cover;
						display: block;
						width: 300px;
						position: absolute;
						height: 245px;
						animation: fadeInUp 1.5s linear;
					}
					img:nth-child(3) {
						padding: 10px;
						bottom: 0;
						object-fit: cover;
						display: block;
						width: 300px;
						position: absolute;
						right: 0;
						height: 100%;
						animation: fadeInUp 2s linear;
					}
				}
				.system_content {
					padding: 90px 40px 30px;
					margin: 0 0 0 300px;
					z-index: 99;
					overflow: hidden;
					color: #666;
					background: none;
					width: calc(100% - 600px);
					font-size: 16px;
					line-height: 30px;
					position: inherit;
					height: 450px;
				}
				.system_idea1 {
					padding: 0;
					margin: 0;
					z-index: 0;
					overflow: hidden;
					color: #666;
					background: none;
					width: 100%;
					font-size: 16px;
					line-height: 30px;
					height: 1px;
				}
				.system_idea2 {
					background: url(http://codegen.caihongy.cn/20201114/7856ba26477849ea828f481fa2773a95.jpg) 0% 0% / cover no-repeat;
					display: none;
					width: 285px;
					height: 100px;
				}
				.system_idea3 {
					background: url(http://codegen.caihongy.cn/20201114/7856ba26477849ea828f481fa2773a95.jpg) 0% 0% / cover no-repeat;
					display: none;
					width: 285px;
					height: 100px;
				}
				.system_idea4 {
					background: url(http://codegen.caihongy.cn/20201114/7856ba26477849ea828f481fa2773a95.jpg) 0% 0% / cover no-repeat;
					display: none;
					width: 285px;
					height: 100px;
				}
				.system_more {
					border: 1px solid #eee;
					margin: 10px 20px  0 0;
					z-index: 999;
					top: 30px;
					background: #fff;
					display: block;
					width: 110px;
					line-height: 32px;
					position: absolute;
					right: 300px;
					float: right;
					text-align: center;
					span:nth-child(1) {
						color: #333;
						font-size: 15px;
					}
					span:nth-child(2) {
						color: #333;
						font-size: 15px;
					}
				}
				.system_more:hover {
					cursor: pointer;
					opacity: 1;
				}
			}
		}
		.news {
			padding: 50px 0 30px;
			margin: 0;
			background: url(http://codegen.caihongy.cn/20241121/b5ac7c8b429e458b90f5b06dfb37f2e3.jpg) fixed no-repeat center top / cover,#fff;
			width: 100%;
			border-color: #b7d57330;
			border-width: 1px 0;
			position: relative;
			border-style: solid;
			order: 8;
			.news_title_box {
				padding: 0px;
				margin: 0 0 20px;
				flex-direction: column;
				background: none;
				display: flex;
				width: 100%;
				justify-content: center;
				position: relative;
				text-align: left;
				.news_title {
					margin: 0 10px 0 0;
					color: #333;
					background: none;
					font-weight: 600;
					width: auto;
					font-size: 26px;
					line-height: 36px;
					text-align: center;
				}
				.news_subhead {
					margin: 0;
					color: #999;
					width: auto;
					font-size: 18px;
					line-height: 30px;
					text-align: center;
				}
			}
			.index-pv1 .animation-box:hover {
				transform: rotate(0deg) scale(1) skew(0deg, 0deg) translate3d(0px, 0px, 0px);
				-webkit-perspective: 1000px;
				perspective: 1000px;
				transition: 0.3s;
				z-index: 1;
			}
			.index-pv1 .animation-box img:hover {
				transform: rotate(0deg) scale(1) skew(0deg, 0deg) translate3d(0px, 0px, 0px);
				-webkit-perspective: 1000px;
				perspective: 1000px;
				transition: 0.3s;
			}
			.list13 {
				padding: 0;
				margin: 0 auto;
				color: #888;
				background: none;
				width: 80%;
				font-size: 14px;
				height: auto;
				.top {
					margin: 0 0 10px;
					background: none;
					display: flex;
					width: 100%;
					justify-content: space-between;
					height: auto;
					.left {
						padding: 0 0 0 20px;
						width: 50%;
						height: auto;
						order: 2;
						.list-item {
							cursor: pointer;
							border: 1px solid #eee;
							padding: 20px;
							margin: 0 0 16px;
							background: rgba(255,255,255,.9);
							width: 100%;
							height: auto;
							.name {
								overflow: hidden;
								color: #333;
								white-space: nowrap;
								font-weight: 600;
								width: 100%;
								font-size: 16px;
								line-height: 1.5;
								text-overflow: ellipsis;
							}
							.desc {
								margin: 5px 0;
								overflow: hidden;
								color: #666;
								width: 100%;
								font-size: 14px;
								line-height: 24px;
								height: 48px;
							}
							.time_item {
								padding: 0 10px 0 0;
								display: inline-block;
								.icon {
									margin: 0 2px 0 0;
									line-height: 1.5;
								}
								.label {
									display: none;
									line-height: 1.5;
								}
								.text {
									line-height: 1.5;
								}
							}
							.publisher_item {
								padding: 0 10px 0 0;
								display: inline-block;
								.icon {
									margin: 0 2px 0 0;
									line-height: 1.5;
								}
								.label {
									display: none;
									line-height: 1.5;
								}
								.text {
									line-height: 1.5;
								}
							}
							.like_item {
								padding: 0 10px 0 0;
								display: inline-block;
								.icon {
									margin: 0 2px 0 0;
									line-height: 1.5;
								}
								.label {
									display: none;
									line-height: 1.5;
								}
								.text {
									line-height: 1.5;
								}
							}
							.collect_item {
								padding: 0 10px 0 0;
								display: inline-block;
								.icon {
									margin: 0 2px 0 0;
									line-height: 1.5;
								}
								.label {
									display: none;
									line-height: 1.5;
								}
								.text {
									line-height: 1.5;
								}
							}
							.view_item {
								padding: 0 10px 0 0;
								display: inline-block;
								.icon {
									margin: 0 2px 0 0;
									line-height: 1.5;
								}
								.label {
									display: none;
									line-height: 1.5;
								}
								.text {
									line-height: 1.5;
								}
							}
						}
					}
					.news-swiper13 {
						width: 50%;
						height: auto;
						.swiper-slide {
							.list-item {
								width: 100%;
								position: relative;
								height: auto;
								img {
									cursor: pointer;
									object-fit: cover;
									display: block;
									width: 100%;
									height: 476px;
								}
								.infoBox {
									left: 0;
									bottom: 0;
									background: rgba(0, 0, 0, .5);
									width: 100%;
									position: absolute;
									.name {
										padding: 0 10px;
										overflow: hidden;
										color: #fff;
										white-space: nowrap;
										width: 100%;
										font-size: 16px;
										line-height: 44px;
										text-overflow: ellipsis;
									}
								}
							}
						}
						/deep/.swiper-pagination {
							left: 0;
							bottom: 10px;
							width: 100%;
							text-align: right;
							/deep/ span.swiper-pagination-bullet {
								border-radius: 100%;
								margin: 0 4px;
								background: #fff;
								display: inline-block;
								width: 10px;
								opacity: .3;
								height: 10px;
							}
							
							/deep/ span.swiper-pagination-bullet:hover {
								background: #b7d575;
								opacity: 1;
							}
							
							/deep/ span.swiper-pagination-bullet.swiper-pagination-bullet-active {
								background: #b7d575;
								opacity: 1;
							}
						}
					}
				}
				.bottom {
					margin: 20px 0 0;
					display: none;
					width: 100%;
					justify-content: space-between;
					height: auto;
					.list-item {
						cursor: pointer;
						background: #fff;
						width: 24%;
						position: relative;
						height: auto;
						img {
							object-fit: cover;
							display: block;
							width: 100%;
							height: 250px;
						}
						.name {
							padding: 0 10px;
							overflow: hidden;
							color: #333;
							white-space: nowrap;
							font-weight: 600;
							width: 100%;
							font-size: 15px;
							line-height: 30px;
							text-overflow: ellipsis;
						}
						.desc {
							padding: 0 10px;
							overflow: hidden;
							white-space: nowrap;
							width: 100%;
							line-height: 24px;
							text-overflow: ellipsis;
							height: 24px;
						}
						.time_item {
							padding: 0 0 0 10px;
							display: inline-block;
							.icon {
								margin: 0 2px 0 0;
								line-height: 1.5;
							}
							.label {
								display: none;
								line-height: 1.5;
							}
							.text {
								line-height: 1.5;
							}
						}
						.publisher_item {
							padding: 0 0 0 10px;
							display: inline-block;
							.icon {
								margin: 0 2px 0 0;
								line-height: 1.5;
							}
							.label {
								display: none;
								line-height: 1.5;
							}
							.text {
								line-height: 1.5;
							}
						}
						.like_item {
							padding: 0 0 0 10px;
							display: inline-block;
							.icon {
								margin: 0 2px 0 0;
								line-height: 1.5;
							}
							.label {
								display: none;
								line-height: 1.5;
							}
							.text {
								line-height: 1.5;
							}
						}
						.collect_item {
							padding: 0 0 0 10px;
							display: inline-block;
							.icon {
								margin: 0 2px 0 0;
								line-height: 1.5;
							}
							.label {
								display: none;
								line-height: 1.5;
							}
							.text {
								line-height: 1.5;
							}
						}
						.view_item {
							padding: 0 0 0 10px;
							display: inline-block;
							.icon {
								margin: 0 2px 0 0;
								line-height: 1.5;
							}
							.label {
								display: none;
								line-height: 1.5;
							}
							.text {
								line-height: 1.5;
							}
						}
					}
				}
			}
			.moreBtn {
				border: 1px solid #eee;
				cursor: pointer;
				padding: 0;
				margin: 20px auto;
				background: rgba(255,255,255,1);
				display: block;
				width: 120px;
				line-height: 32px;
				text-align: center;
				animation: fadeInUp 1s linear;
				.text {
					color: #333;
					font-size: 15px;
				}
				.icon {
					color: #333;
					font-size: 15px;
				}
			}
		}
		.recommend {
			padding: 50px 0 50px;
			margin: 0;
			background: url(http://codegen.caihongy.cn/20241118/666bdbcd87de48cc8681fc7c3ab8c447.jpg) no-repeat center top / cover,#fff;
			width: 100%;
			position: relative;
			order: 3;
			.recommend_title_box {
				padding: 0;
				margin: 0 auto;
				flex-direction: column;
				background: none;
				display: flex;
				width: 100%;
				align-items: center;
				position: relative;
				text-align: center;
				.recommend_title {
					margin: 0 10px 0 0;
					color: #333;
					background: none;
					font-weight: 600;
					width: auto;
					font-size: 26px;
					line-height: 40px;
					text-align: center;
				}
				.recommend_subhead {
					margin: 0;
					color: #999;
					width: auto;
					font-size: 18px;
					line-height: 40px;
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
			.list16 {
				padding: 0;
				margin: 40px auto 0;
				color: #333;
				background: none;
				display: flex;
				width: 80%;
				font-size: 14px;
				flex-wrap: wrap;
				height: auto;
				.list-item {
					border: 1px solid #eee;
					padding: 0;
					margin: 0 10px 20px;
					flex-direction: column;
					background: #fff;
					display: flex;
					width: calc(20% - 20px);
					position: relative;
					height: auto;
					.img {
						border: 0px solid #e8d1ad;
						padding: 10px;
						overflow: hidden;
						background: none;
						width: 100%;
						height: 200px;
						img {
							object-fit: cover;
							display: block;
							width: 100%;
							height: 100%;
						}
					}
					.infoBox {
						padding: 10px 10px;
						overflow: hidden;
						display: flex;
						width: 100%;
						height: auto;
						.info-left {
							padding: 0;
							width: 100%;
							line-height: 24px;
							.name {
								padding: 0 10px;
								overflow: hidden;
								color: #333;
								white-space: nowrap;
								font-weight: 600;
								width: 100%;
								font-size: 15px;
								line-height: 24px;
								text-overflow: ellipsis;
							}
							.price {
								padding: 0 10px;
								color: #f00;
								font-size: 16px;
								line-height: 2;
							}
							.time_item {
								padding: 0 10px;
								display: inline-block;
								.icon {
									margin: 0 2px 0 0;
									display: none;
								}
								.label {
								}
								.text {
								}
							}
							.publisher_item {
								padding: 0 10px;
								display: inline-block;
								.icon {
									margin: 0 2px 0 0;
									display: none;
								}
								.label {
								}
								.text {
								}
							}
							.like_item {
								padding: 0 10px;
								display: inline-block;
								.icon {
									margin: 0 2px 0 0;
									display: none;
								}
								.label {
								}
								.text {
								}
							}
							.collect_item {
								padding: 0 10px;
								display: inline-block;
								.icon {
									margin: 0 2px 0 0;
									display: none;
								}
								.label {
								}
								.text {
								}
							}
							.view_item {
								padding: 0 10px;
								display: inline-block;
								.icon {
									margin: 0 2px 0 0;
									display: none;
								}
								.label {
								}
								.text {
								}
							}
						}
						.desc {
							color: #666;
							flex: 1;
							display: none;
							font-size: 14px;
							line-height: 1.5;
						}
					}
				}
				.list-item:hover {
					cursor: pointer;
					border: 1px solid #b7d573;
					background: #b7d57320;
					.infoBox {
						.info-left {
							.name {
							}
							.price {
							}
							.time_item {
								.icon {
								}
								.label {
								}
								.text {
								}
							}
							.publisher_item {
								.icon {
								}
								.label {
								}
								.text {
								}
							}
							.like_item {
								.icon {
									color: #fff;
								}
								.label {
								}
								.text {
								}
							}
							.collect_item {
								.icon {
								}
								.label {
								}
								.text {
								}
							}
							.view_item {
								.icon {
								}
								.label {
								}
								.text {
								}
							}
						}
						.desc {
							color: #fff;
						}
					}
				}
			}
			.moreBtn {
				border: 1px solid #eee;
				cursor: pointer;
				padding: 0 20px;
				margin: 20px auto;
				background: #fff;
				display: block;
				width: 126px;
				line-height: 32px;
				text-align: center;
				animation: fadeInUp 1s linear;
				.text {
					color: #333;
					font-size: 15px;
				}
				.icon {
					color: #333;
					font-size: 15px;
				}
			}
		}
		.lists {
			padding: 40px 0 60px;
			margin: 0;
			background: url() no-repeat center center;
			width: 100%;
			position: relative;
			text-align: center;
			order: 4;
			.list_title_box {
				padding: 0px;
				margin: 0 0 30px;
				flex-direction: column;
				background: none;
				display: flex;
				width: 100%;
				align-items: center;
				position: relative;
				flex-wrap: wrap;
				text-align: center;
				.list_title {
					margin: 0;
					color: #333;
					background: none;
					font-weight: 600;
					width: auto;
					font-size: 26px;
					line-height: 30px;
					text-align: center;
				}
				.list_subhead {
					margin: 0;
					color: #999;
					background: none;
					width: auto;
					font-size: 18px;
					line-height: 36px;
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
			.list16 {
				padding: 0;
				margin: 30px auto 0;
				color: #666;
				background: none;
				display: flex;
				width: 80%;
				font-size: 14px;
				justify-content: space-between;
				flex-wrap: wrap;
				height: auto;
				.list-item {
					cursor: pointer;
					border: 1px solid #eee;
					padding: 10px;
					margin: 0 0 20px;
					background: #fff;
					display: flex;
					width: 49%;
					position: relative;
					height: auto;
					.img {
						border: 0px solid red;
						padding: 0;
						overflow: hidden;
						width: 200px;
						height: 200px;
						img {
							object-fit: cover;
							display: block;
							width: 100%;
							height: 100%;
						}
					}
					.infoBox {
						padding: 0 10px;
						overflow: hidden;
						flex: 1;
						display: flex;
						height: auto;
						.info-left {
							padding: 10px 0 0;
							flex: 1;
							width: 50%;
							line-height: 24px;
							text-align: left;
							.name {
								padding: 0 10px;
								overflow: hidden;
								color: #333;
								white-space: nowrap;
								font-weight: 600;
								width: 100%;
								font-size: 15px;
								line-height: 24px;
								text-overflow: ellipsis;
							}
							.price {
								padding: 5px 10px;
								color: #f00;
								font-size: 16px;
								line-height: 1.5;
							}
							.time_item {
								padding: 0 10px;
								display: inline-block;
								.icon {
									margin: 0 2px 0 0;
									display: none;
								}
								.label {
								}
								.text {
								}
							}
							.publisher_item {
								padding: 0 10px;
								display: inline-block;
								.icon {
									margin: 0 2px 0 0;
									display: none;
								}
								.label {
								}
								.text {
								}
							}
							.like_item {
								padding: 0 10px;
								display: inline-block;
								.icon {
									margin: 0 2px 0 0;
									display: none;
								}
								.label {
								}
								.text {
								}
							}
							.collect_item {
								padding: 0 10px;
								display: inline-block;
								.icon {
									margin: 0 2px 0 0;
									display: none;
								}
								.label {
								}
								.text {
								}
							}
							.view_item {
								padding: 0 10px;
								display: inline-block;
								.icon {
									margin: 0 2px 0 0;
									display: none;
								}
								.label {
								}
								.text {
								}
							}
						}
						.desc {
							color: #666;
							display: none;
							width: 50%;
							font-size: 14px;
							line-height: 1.5;
						}
					}
				}
				.list-item:hover {
					cursor: pointer;
					border: 1px solid #b7d573;
					background: #b7d57320;
					.infoBox {
						.info-left {
							.name {
								color: #333;
							}
							.price {
								color: #f00;
							}
							.time_item {
								.icon {
									color: #333;
								}
								.label {
									color: #333;
								}
								.text {
									color: #333;
								}
							}
							.publisher_item {
								.icon {
									color: #333;
								}
								.label {
									color: #333;
								}
								.text {
									color: #333;
								}
							}
							.like_item {
								.icon {
									color: #333;
								}
								.label {
									color: #333;
								}
								.text {
									color: #333;
								}
							}
							.collect_item {
								.icon {
									color: #333;
								}
								.label {
									color: #333;
								}
								.text {
									color: #333;
								}
							}
							.view_item {
								.icon {
									color: #333;
								}
								.label {
									color: #333;
								}
								.text {
									color: #333;
								}
							}
						}
						.desc {
							color: #fff;
						}
					}
				}
			}
			.moreBtn {
				border: 1px solid #eee;
				cursor: pointer;
				padding: 0 20px;
				margin: 20px auto 0;
				background: #fff;
				display: inline-block;
				width: auto;
				line-height: 36px;
				text-align: center;
				.text {
					color: #333;
					font-size: 15px;
				}
				.icon {
					color: #333;
					font-size: 15px;
				}
			}
		}
	}
</style>
