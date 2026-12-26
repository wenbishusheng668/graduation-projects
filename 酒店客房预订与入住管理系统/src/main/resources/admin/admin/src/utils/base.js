const base = {
    get() {
        return {
            url : "http://localhost:8080/springbootvesvc6d2/",
            name: "springbootvesvc6d2",
            // 退出到首页链接
            indexUrl: 'http://localhost:8080/springbootvesvc6d2/front/dist/index.html'
        };
    },
    getProjectName(){
        return {
            projectName: "酒店客户管理系统的设计与实现"
        } 
    }
}
export default base
