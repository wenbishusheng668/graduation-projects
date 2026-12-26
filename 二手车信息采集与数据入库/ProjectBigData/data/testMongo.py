from pymongo import MongoClient

# 连接到本地 MongoDB 实例
client = MongoClient('mongodb://localhost:27017/')

# 选择数据库，如果该数据库不存在会自动创建
db = client["Car"]

# 选择集合，如果该集合不存在会自动创建
collection = db["mycollection2"]

# 插入数据（示例）
data = {
    "name": "John Doe",
    "age": 30,
    "city": "Shanghai"
}
result = collection.insert_one(data)
print(f"Inserted document with _id: {result.inserted_id}")

# 查询数据（示例）
query = {"name": "John Doe"}
document = collection.find_one(query)
print(f"Found document: {document}")

# 更新数据（示例）
collection.update_one({"name": "John Doe"}, {"$set": {"age": 31}})


