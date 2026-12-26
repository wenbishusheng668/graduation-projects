from matplotlib import pyplot as plt
from pandas import DataFrame
import pandas as pd
from pathlib import Path
from mlxtend.preprocessing import TransactionEncoder
from mlxtend.frequent_patterns import apriori, association_rules

class DataAnalysis:
    def __init__(self):
        path = Path(__file__).parent / 'data' /'liepin.csv'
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
            (rules['lift'] > 1.5) &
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

class Prediction:
    def __init__(self):
        self.data = DataAnalysis()

    def get_rules(self):
        rules = self.data.data_analysis()
        report = rules.sort_values('lift', ascending=False)
        return report, rules

    def rule_quality_distribution(self):
        report, rules = self.get_rules()
        result = report[['support', 'confidence', 'lift']]
        return result

    def frequent_items(self):
        report, rules = self.get_rules()
        lift = report['lift']
        rules = rules[['antecedents', 'consequents']]
        key = []
        value = []
        for rule, l in zip(rules.to_dict(orient='records'), lift):
            word_befor = ''.join([i.split(':')[1] for i in list(rule.get('antecedents'))])
            word_after = ''.join([i.split(':')[1] for i in list(rule.get('consequents'))])
            value.append(round(l, 2))
            key.append(f"{word_befor}\n{word_after}")
        return key, value

    def frequent_lines(self):
        report, rules = self.get_rules()
        rules = rules[['antecedents', 'consequents']]
        result = report[['support', 'confidence', 'lift']]
        json_data = []
        key = result.columns.to_list()
        for rule, r in zip(rules.to_dict(orient='records'), result.to_dict(orient='records')):
            word_befor = ''.join([i.split(':')[1] for i in list(rule.get('antecedents'))])
            word_after = ''.join([i.split(':')[1] for i in list(rule.get('consequents'))])
            name = f"{word_befor}->{word_after}"
            value = [round(r.get('support'),4), round(r.get('confidence'), 4), round(r.get('lift'), 4)]
            json_data.append({'name':name, 'data':value})
        return json_data, key

    def educational(self):
        info = self.data.data.copy()
        edu_level = info['requireEduLevel'].value_counts().to_dict()
        json_data = []
        for k, v in edu_level.items():
            json_data.append([k,v])
        return json_data

    def comprehensive_analysis(self):
        info = self.data.data.copy()
        values = list(info['requireEduLevel'].value_counts().to_dict().keys())
        v = ['互联网', '一线城市（北京、上海、广州、深圳）', '1-3年工作经验', '薪资：10-15k', '已上市', '数据分析岗位']
        keys = []
        for k in values:
            d = info[info['requireEduLevel']==k]
            hangye = int(d['compIndustry'].value_counts().get('互联网', 0))
            dq = d['dq'].str.split('-').str.get(0).value_counts().to_dict()
            dq_count = dq.get('北京', 0)+dq.get('上海', 0)+dq.get('广州', 0)+dq.get('深圳', 0)
            work_years = d['requireWorkYears'].value_counts().to_dict().get('1-3年', 0)
            salary = d['salary'].value_counts().to_dict().get('10-15k', 0)
            compStage = d['compStage'].value_counts().to_dict().get('已上市', 0)
            post = int(d[d['title'].str.contains('数据分析')].count()['title'])
            result = {'name': k, 'data': [hangye, dq_count, work_years, salary, compStage, post]}
            keys.append(result)
        return keys, v

    def edu_level_salary(self):
        info = self.data.data.copy()
        data = info[info['title'].str.contains('数据分析')].copy()
        keys = list(data['requireEduLevel'].value_counts().to_dict().keys())
        data1 = []
        data2 = []
        for key in keys:
            info1 = data[data['requireEduLevel'] == key].copy()
            pattern = r'(?P<min_salary>\d+)(?:-(?P<max_salary>\d+))?(?P<unit>[kK万])?·?(?P<bonus_months>\d+)薪?|(面议)'
            extracted = info1['salary'].str.extract(pattern)
            # 处理提取结果
            info1['min_salary'] = extracted['min_salary'].fillna(0).astype(float)
            info1['max_salary'] = extracted['max_salary'].fillna(extracted['min_salary']).astype(float)
            info1['unit'] = extracted['unit'].str.lower().replace({'万': 'w', 'k': 'k'})
            info1['bonus_months'] = extracted['bonus_months'].fillna(0).astype(int)
            info1['is_negotiable'] = info1['salary'].str.contains('面议')  # 标记面议
            info1[['min_rmb', 'max_rmb']] = info1.apply(self.convert_to_yuan, axis=1, result_type='expand')
            info1['avg_monthly'] = (info1['min_rmb'] + info1['max_rmb']) / 2
            data1.append(info1[info1['avg_monthly']>1000]['avg_monthly'][:7])
        for i, j in enumerate(data1):
            for k, v in enumerate(j):
                data2.append([i, k, v])
        return data2, keys

    def convert_to_yuan(self, row):
        if row['unit'] == 'k':
            return row['min_salary'] * 1000, row['max_salary'] * 1000
        elif row['unit'] == 'w':
            return row['min_salary'] * 10000, row['max_salary'] * 10000
        else:
            return row['min_salary'], row['max_salary']

    def data_all(self):
        info = self.data.data.copy().fillna('').to_dict(orient='records')
        return info


if __name__ == '__main__':
    predict = Prediction()

    predict.data_all()