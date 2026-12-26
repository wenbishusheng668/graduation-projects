from customer.sniper import base
from sqlalchemy import Column, Integer, String


class ProvinceModel(base.Base):
    """
    请按照爬取字段设置模型字段
    """
    __tablename__ = 'province'
    id = Column(Integer, primary_key=True)
    code = Column(String(10))


if __name__ == '__main__':
    ProvinceModel.metadata.create_all(base.base_engin)
