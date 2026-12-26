import jieba
from matplotlib import pylab as plt
from wordcloud import WordCloud
import numpy as np
from PIL import Image
from pymysql import *


def get_img(field,targetImageSrc,resImageSrc):
    conn = connect(host='localhost',user='root',password='',database='newcar',charset='utf8mb4')
    cusor = conn.cursor()
    sql = f"select {field} from carinfo"
    cusor.execute(sql)
    data = cusor.fetchall()

    text = ''
    for i in data:
        if i[0] != '':
            tarArr = i
            for j in tarArr:
                text += j

    cusor.close()
    cusor.close()
    data_cut = jieba.cut(text,cut_all=False)
    string = ' '.join(data_cut)

    #词云图生成
    img = Image.open(targetImageSrc)
    img_arr = np.array(img)
    wc = WordCloud(
        background_color='#fff',
        font_path='STHUPO.TTF',
        mask=img_arr
    )

    wc.generate_from_text(string)

    #绘制
    fig = plt.figure(1)
    plt.imshow(wc)
    plt.axis('off')

    plt.savefig(resImageSrc,dpi=800,bbox_inches='tight',pad_inches=-0.1)

get_img('carTags','./static/static/tree.jpg','./static/static/cloudImg/carTagsCloud')

