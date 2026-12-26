from sniper import base
from sqlalchemy import Column, Integer, String


class ZufangModel(base.Base):
    """
    请按照爬取字段设置模型字段
    """
    __tablename__ = 'zufang'
    id = Column(Integer, primary_key=True)
    detail_url = Column(String(255))


if __name__ == '__main__':
    ZufangModel.metadata.create_all(base.base_engin)
