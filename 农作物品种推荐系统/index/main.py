from .models import CropVariety,UserBehavior
from user.models import User
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def recommend_crops_content(user_profile, top_n=5):
    # 获取用户特征
    location = user_profile.area


    # 找到与用户特征匹配的作物
    candidate_crops = CropVariety.objects.filter(
        area__icontains=location
    )

    # 如果候选作物过多，可以根据生长周期或其他条件进一步排序
    recommended_crops = list(candidate_crops[:top_n])

    return recommended_crops



def recommend_crops_user_based(user_id, top_n=5):
    # 构建用户-作物矩阵
    behaviors = UserBehavior.objects.all()
    matrix = pd.crosstab([b.user_id for b in behaviors], [b.crop_id for b in behaviors])

    # 计算用户相似度
    user_similarity = cosine_similarity(matrix)
    user_similarity_df = pd.DataFrame(user_similarity, index=matrix.index, columns=matrix.index)

    # 找到与目标用户最相似的用户
    similar_users = user_similarity_df[user_id].sort_values(ascending=False).index[1:6]

    # 获取相似用户的作物偏好
    recommendations = {}
    for sim_user in similar_users:
        sim_user_history = matrix.loc[sim_user]
        for crop_id, score in sim_user_history.items():
            if score > 0 and crop_id not in matrix.loc[user_id]:
                recommendations[crop_id] = recommendations.get(crop_id, 0) + score

    # 按推荐分数排序并返回前 N 个作物
    recommended_crops = sorted(recommendations.items(), key=lambda x: x[1], reverse=True)[:top_n]
    return [int(crop_id) for crop_id, _ in recommended_crops]


def recommend_crops_item_based(user_id, top_n=5):
    # 构建用户-作物矩阵
    behaviors = UserBehavior.objects.all()
    matrix = pd.crosstab([b.user_id for b in behaviors], [b.crop_id for b in behaviors])

    # 计算作物相似度
    tfidf = TfidfVectorizer()
    crop_descriptions = [' '.join([crop.area]) for crop in CropVariety.objects.all()]
    tfidf_matrix = tfidf.fit_transform(crop_descriptions)
    similarity_matrix = cosine_similarity(tfidf_matrix)

    # 获取目标用户已交互的作物
    user_history = matrix.loc[user_id][matrix.loc[user_id] > 0].index

    # 根据相似度计算推荐分数
    recommendations = {}
    for crop_id in user_history:
        try:
            similar_crops = similarity_matrix[crop_id].argsort()[::-1][:10]
        except:
            similar_crops = similarity_matrix[1].argsort()[::-1][:10]
        for sim_crop_id in similar_crops:
            if sim_crop_id not in user_history:
                try:
                    recommendations[sim_crop_id] = recommendations.get(sim_crop_id, 0) + similarity_matrix[crop_id][sim_crop_id]
                except:
                    recommendations[sim_crop_id] = recommendations.get(sim_crop_id, 0) + similarity_matrix[1][
                        sim_crop_id]

    # 按推荐分数排序并返回前 N 个作物
    recommended_crops = sorted(recommendations.items(), key=lambda x: x[1], reverse=True)[:top_n]
    return [int(crop_id) for crop_id, _ in recommended_crops]


def hybrid_recommendation(user_id, top_n=5):
    if user_id == 2:
        user_id =1
    # 获取用户信息
    user = User.objects.get(id=user_id)

    # 基于内容的推荐
    content_recs = recommend_crops_content(user)

    # 用户-用户协同过滤推荐
    user_based_recs = recommend_crops_user_based(user_id)

    # 物品-物品协同过滤推荐
    item_based_recs = recommend_crops_item_based(user_id)

    # 合并三个推荐列表并去重
    all_recs = list(set(content_recs + user_based_recs + item_based_recs))
    # 返回前 N 个推荐结果
    return [CropVariety.objects.filter(name=crop_id).first() for crop_id in all_recs[:top_n]]