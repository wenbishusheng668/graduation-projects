from matplotlib import pyplot as plt
from pandas import DataFrame
import pandas as pd
from pathlib import Path
from mlxtend.preprocessing import TransactionEncoder
from mlxtend.frequent_patterns import apriori, association_rules
from itertools import chain
import seaborn as sns
import networkx as nx
from IPython.display import HTML
import matplotlib.font_manager as fm

class DataAnalysis:
    def __init__(self):
        path = Path(__file__).parent.parent / 'data' /'liepin.csv'
        self.data = DataFrame(pd.read_csv(path))

    def data_analysis(self):
        info = self.data[self.data['title'].str.contains('数据分析')].copy()
        info['requireWorkYears'] = info['requireWorkYears'].fillna('无')
        info['requireEduLevel'] = info['requireEduLevel'].fillna('无')
        # info, columns_to_process = self.create_transaction()
        info['transaction'] = info.apply(self.create_transaction, axis=1)

        # 过滤空事务
        info = info[info['transaction'].apply(len) > 0]
        # 转换事务数据
        te = TransactionEncoder()
        te_ary = te.fit_transform(info['transaction'])
        df = pd.DataFrame(te_ary, columns=te.columns_)
        # # 执行 Apriori
        frequent_itemsets = apriori(df,
                                    min_support=0.005,
                                    use_colnames=True,
                                    )
        rules = association_rules(frequent_itemsets,
                                  metric="lift",
                                  min_threshold=0.3)
        # # 阶段2：提高质量标准
        quality_rules = rules[
            (rules['confidence'] > 0.3) &
            (rules['lift'] > 1.5)&
            (rules['lift'] < 70)
            ].sort_values(by='lift', ascending=False)
        #
        # # 结果过滤
        rules = rules[rules['lift'] > 1].sort_values(by="lift", ascending=False)
        # # 添加杠杆率和确信度
        rules['leverage'] = rules['support'] - (rules['antecedent support'] * rules['consequent support'])
        rules['conviction'] = (1 - rules['antecedent support']) / (1 - rules['confidence'])
        # # 6. 生成分析报告
        report = quality_rules[['antecedents', 'consequents', 'support', 'confidence', 'lift']]
        result = quality_rules[['antecedents', 'support', 'confidence', 'lift']]
        return quality_rules

    def create_transaction(self, row):
        transaction = []
        transaction.append(f"岗位: {row['title']}")
        transaction.extend([f"学历: {row['requireEduLevel']}"])
        transaction.append(f"工作经验: {row['requireWorkYears']}")
        transaction.append(f"薪资: {row['salary']}")
        transaction.append(f"行业: {row['compIndustry']}")
        return transaction

    def process_salary(self, s):
        try:
            # 步骤1：去除字母字符
            cleaned = s.replace('k', '').replace('K', '')
            # 步骤2：拆分区间值
            parts = cleaned.split('-')
            # 步骤3：转换为整数并计算
            return [int(float(num)) * 1000 for num in parts if num.isdigit()]
        except:
            return None

    def vectorized_flatten(self, df, cols):
    # 转换为字符串矩阵
        str_df = df[cols].applymap(
            lambda x: ','.join(map(str, x)) if isinstance(x, list) else str(x)
        )
        # 合并列
        return str_df.apply(lambda x: list(chain.from_iterable(x.str.split(','))), axis=1)

    def to_image(self,  head=10, name='关联分析报告'):
        font_path = 'C:/Windows/Fonts/msyh.ttc'  # 微软雅黑
        font_prop = fm.FontProperties(fname=font_path, size=12)
        plt.rcParams['font.family'] = font_prop.get_name()
        plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题
        rules = self.data_analysis().head(head)
        report = rules.sort_values('lift', ascending=False)
        report['rule'] = report.apply(
            lambda x: f"{set(x['antecedents'])} => {set(x['consequents'])}",
            axis=1
        )
        print(report)
        # 创建可视化
        # plt.figure(figsize=(20, 25))
        #
        # # 1. 规则指标分布
        if name=='规则质量分布':
            sns.scatterplot(
                x='support', y='confidence',
                size='lift', hue='lift',
                data=report, palette='viridis', sizes=(50, 200)
            )
            plt.title(name)
            self.save_image(name=name, plt_=plt)
        # plt.show()

        # # 2. 提升度TOP10
        elif name=='提升度规则':
            sns.barplot(x='lift', y='rule', data=report, palette='Blues_d')
            plt.title(name)
            self.save_image(name=name, plt_=plt)
        #
        # # 3. 关联网络图
        elif name=='关联网络图':
            G = nx.DiGraph()
            for _, row in report.iterrows():
                G.add_edge(
                    ', '.join(row['antecedents']),
                    ', '.join(row['consequents']),
                    weight=row['lift']
                )
            pos = nx.spring_layout(G)
            nx.draw(G, pos, with_labels=True, node_size=1500,
                    node_color='skyblue', edge_color='gray',
                    width=[d['weight'] * 0.5 for (u, v, d) in G.edges(data=True)])
            plt.title(name)
            self.save_image(name=name, plt_=plt)
        # 4. 平行坐标图
        elif name=='平行坐标图':
            ax = pd.plotting.parallel_coordinates(
                report[['support', 'confidence', 'lift', 'rule']],
                'rule', colormap='viridis'
            )
            plt.xticks(rotation=20)
            legend = ax.get_legend()
            if legend:
                legend.prop.set_size(8)  # 图例文本
                legend.get_title().set_fontsize(5)
            plt.title(name)
            self.save_image(name=name, plt_=plt)
            plt.tight_layout()
        # 生成交互式报告
        elif name=='业务解读':
            html_report = f"""
                <html>
                <head><title>关联分析报告</title></head>
                <body>
                    <h1>核心指标</h1>
                    {report[['rule', 'support', 'confidence', 'lift']].to_html(index=False)}
                    <h1>可视化分析</h1>
                    <img src='规则质量分布.png' width=100%>
                    <img src='提升度规则.png' width=100%>
                    <img src='平行坐标图.png' width=100%>
                    <h2>业务解读</h2>
                    <ul>
                        <li>最强关联：{report.iloc[0]['rule']} (提升度{report.iloc[0]['lift']:.1f})</li>
                        <li>高频组合：{report.loc[report['support'].idxmax()]['rule']}</li>
                        <li>可靠规则：{report.loc[report['confidence'].idxmax()]['rule']}</li>
                    </ul>
                </body>
                </html>
                 """
            with open('association_report.html', 'w') as f:
                f.write(html_report)

    def save_image(self, name=None, plt_=None):
        filename = Path(__file__).parent /f'{name}.png'
        print(filename)
        plt_.savefig(filename, dpi=300)

    def report(self):
        # self.to_image(name='规则质量分布', head=50)
        # self.to_image(name='提升度规则', head=20)
        self.to_image(name='平行坐标图', head=5)
        # self.to_image(name='关联网络图')
        self.to_image(head=50, name='业务解读')
if __name__ == '__main__':
    data = DataAnalysis()
    data.report()
