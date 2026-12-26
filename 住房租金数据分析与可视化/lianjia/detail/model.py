from sniper import base
from sqlalchemy import Column, Integer, String


class DetailModel(base.Base):
    """
    请按照爬取字段设置模型字段
    """
    __tablename__ = 'detail'
    id = Column(Integer, primary_key=True)
    url = Column(String(255))
    title = Column(String(255), info={'comment': '标题'})
    price = Column(String(255), info={'comment': '价格'})
    payment = Column(String(255), info={'comment': '付款方式'})
    rental = Column(String(255), info={'comment': '租赁方式'})
    house_type = Column(String(255), info={'comment': '户型'})
    house_orientation = Column(String(255), info={'comment': '朝向'})
    aero = Column(String(255), info={'comment': '小区'})
    diqu = Column(String(255), info={'comment': '区域'})
    addr = Column(String(255), info={'comment': '地址'})
    liangdian = Column(String(255), info={'comment': '亮点'})
    house_describe = Column(String(255), info={'comment': '房屋详情'})
    building_type = Column(String(255), info={'comment': '建筑类型'})
    wuye_pay = Column(String(255), info={'comment': '物业费'})



if __name__ == '__main__':
    DetailModel.metadata.create_all(base.base_engin)
