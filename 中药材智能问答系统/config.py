# Neo4j数据库配置
NEO4J_URI = "neo4j://localhost:7687"
NEO4J_USER = "neo4j"
NEO4J_PASSWORD = ""
NEO4J_DATABASE = "neo4j"

# 数据路径配置
DATA_DIR = "./tcmoc-master/books"
PROCESSED_DATA_DIR = "./data"

# 书籍分类编码
CATEGORY_MAPPING = {
    "1": "医经类",
    "2": "基础理论",
    "3": "伤寒金匮",
    "4": "诊法类",
    "5": "针灸推拿",
    "6": "本草",
    "7": "方书",
    "8": "临证各科",
    "9": "养生",
    "10": "医案医话医论",
    "11": "医史",
    "12": "综合性著作"
}

# 重点处理的类别（本草和方书）
PRIORITY_CATEGORIES = ["6", "7"]
