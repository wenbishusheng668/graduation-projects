from customer.sniper import base
from sqlalchemy import Column, Integer, String


class LiepinModel(base.Base):
    """
    请按照爬取字段设置模型字段
    """
    __tablename__ = 'liepin'
    id = Column(Integer, primary_key=True)
    compIndustry = Column(String(255), info={'comment': '公司行业'})
    compName = Column(String(255), info={'comment': '公司名称'})
    compScale = Column(String(255), info={'comment': '公司规模'})
    compStage = Column(String(255), info={'comment': '公司阶段'})
    dq = Column(String(255), info={'comment': '地区'})
    refreshTime = Column(String(32), info={'comment': '刷新时间'})
    requireEduLevel = Column(String(255), info={'comment': '学历要求'})
    requireWorkYears = Column(String(255), info={'comment': '工作经验'})
    salary = Column(String(255), info={'comment': '薪资'})
    title = Column(String(255), info={'comment': '职位名称'})



if __name__ == '__main__':
    LiepinModel.metadata.create_all(base.base_engin)
