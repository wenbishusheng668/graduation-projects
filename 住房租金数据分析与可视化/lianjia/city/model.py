from sniper import base
from sqlalchemy import Column, Integer, String


class CityModel(base.Base):
    """
    请按照爬取字段设置模型字段
    """
    __tablename__ = 'city'
    id = Column(Integer, primary_key=True)
    href = Column(String(255))


if __name__ == '__main__':
    CityModel.metadata.create_all(base.base_engin)
