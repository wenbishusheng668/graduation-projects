export default {
	baseUrl: 'http://localhost:8080/springbootvesvc6d2/',
	name: '/springbootvesvc6d2',
	indexNav: [
		{
			name: '酒店客房',
			url: '/index/jiudiankefang',
		},
		{
			name: '公告资讯',
			url: '/index/news'
		},
		{
			name: '留言反馈',
			url: '/index/messages'
		},
	],
	cateList: [
		{
			name: '酒店客房',
			refTable: 'kefangleixing',
			refColumn: 'kefangleixing',
		},
		{
			name: '公告资讯',
			refTable: 'newstype',
			refColumn: 'typename',
		},
	]
}
