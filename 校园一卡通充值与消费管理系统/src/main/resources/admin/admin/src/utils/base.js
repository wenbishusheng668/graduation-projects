const base = {
    get() {
        return {
            url : "http://localhost:8080/springbootqc65c2w5/",
            name: "springbootqc65c2w5",
            // 退出到首页链接
            indexUrl: 'http://localhost:8080/springbootqc65c2w5/front/dist/index.html'
        };
    },
    getProjectName(){
        return {
            projectName: "校园一卡通充值与消费管理系统的设计与实现"
        } 
    }
}
export default base
