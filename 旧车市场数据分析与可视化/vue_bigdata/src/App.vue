
<template>
  <div class="home">
    <div class="flex-container">
      <!-- 左侧部分，显示箱线图 -->
      <div class="flex-item left">
        <div id="leftChart" style="width: 100%; height: 100%;"></div>
      </div>

      <!-- 右侧部分，使用 column 布局 -->
      <div class="flex-item right">
        <!-- 右侧上部分，饼图 -->
        <div class="right-item right-top">
          <div id="pieChart" style="width: 100%; height: 100%;"></div>
        </div>

        <!-- 右侧下部分，显示折线图 -->
        <div class="right-item right-bottom">
          <div id="chart" style="width: 100%; height: 100%;"></div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import * as echarts from 'echarts';
import Papa from 'papaparse';

export default {
  name: 'App',
  data() {
    return {
      rawData: [],  // 用于存储首次上牌时间与掉价比率的数据
      brandData: [], // 用于存储新车含税价的品牌数据
      pieData: [],   // 用于存储饼图数据
    };
  },
  mounted() {
    const leftChartDom = document.getElementById('leftChart');
    const rightChartDom = document.getElementById('chart');
    const pieChartDom = document.getElementById('pieChart');
    
    const leftChart = echarts.init(leftChartDom, 'dark');
    const rightChart = echarts.init(rightChartDom, 'dark');
    const pieChart = echarts.init(pieChartDom, 'dark');
    
    this.loadData(leftChart, rightChart, pieChart);  // 初始化时加载数据
  },
  methods: {
    loadData(leftChart, rightChart, pieChart) {
      // 加载首次上牌时间掉价比率的 CSV 数据
      Papa.parse('/data/首次上牌时间_掉价比率平均值.csv', {
        download: true,
        header: true,
        complete: (result) => {
          this.rawData = result.data;  // 保存原始数据
          this.updateChart(rightChart); // 更新右侧折线图
        },
        error: (error) => {
          console.error('Error parsing CSV:', error);
        }
      });

      // 加载品牌和价格的 CSV 数据
      Papa.parse('/data/modified_brands_and_price.csv', {
        download: true,
        header: true,
        complete: (result) => {
          this.brandData = result.data;  // 保存品牌和价格数据
          this.updateLeftChart(leftChart); // 更新左侧箱线图
        },
        error: (error) => {
          console.error('Error parsing CSV:', error);
        }
      });

      // 加载厂商数量数据用于饼图
      Papa.parse('/data/厂商_counts.csv', {
        download: true,
        header: true,
        complete: (result) => {
          this.pieData = result.data;  // 保存厂商数量数据
          this.updatePieChart(pieChart); // 更新右上方饼图
        },
        error: (error) => {
          console.error('Error parsing CSV:', error);
        }
      });
    },

    // 更新右侧折线图
    updateChart(myChart) {
      const pageData = this.getPageData();  // 获取当前页的数据
      const xAxisData = pageData.map(item => item['首次上牌']);  // 获取首次上牌列作为X轴数据
      const yAxisData = pageData.map(item => parseFloat(item['平均掉价比率']));  // 获取掉价比率列作为Y轴数据

      const option = {
        title: {
          text: '首次上牌时间与掉价比率的关系'
        },
        tooltip: {
          trigger: 'axis'
        },
        xAxis: {
          type: 'category',
          data: xAxisData,  // 动态的X轴数据
          name: '距首次上牌时间（月）',
          nameLocation: 'middle',
          nameGap: 30,
        },
        yAxis: {
          type: 'value',
          name: '掉价比率'
        },
        series: [
          {
            name: '掉价比率',
            type: 'line',
            showSymbol: false,
            data: yAxisData  // Y轴数据
          }
        ]
      };

      myChart.setOption(option);
    },

    // 更新左侧箱线图
    updateLeftChart(myChart) {
  if (!this.brandData.length) {
    console.error('品牌数据为空，无法绘制箱线图');
    return;
  }

  // 按厂商分组
  const groupedData = this.brandData.reduce((acc, item) => {
    const brand = item['基本参数.厂商'];
    const rawPrice = item['新车含税价'];

    // 确保字段存在且为有效字符串
    if (rawPrice !== undefined && rawPrice !== null && rawPrice !== '') {
      const price = parseFloat(String(rawPrice).trim()); // 转为字符串后清理多余空格

      if (!isNaN(price) && price > 0) { // 仅保留有效数字
        if (!acc[brand]) acc[brand] = [];
        acc[brand].push(price);
      } else {
        console.warn(`无效价格数据，厂商: ${brand}, 原始值: ${rawPrice}`);
      }
    } else {
      console.warn(`缺失价格数据，厂商: ${brand}, 原始值: ${rawPrice}`);
    }

    return acc;
  }, {});

  // 计算箱线图数据
  const boxplotData = [];
  const categories = [];
  for (const [brand, prices] of Object.entries(groupedData)) {
    const sorted = prices.sort((a, b) => a - b);
    if (sorted.length > 0) {
      const min = Math.min(...sorted);
      const max = Math.max(...sorted);
      const Q1 = this.getQ1(sorted);
      const median = this.getMedian(sorted);
      const Q3 = this.getQ3(sorted);

      boxplotData.push([min, Q1, median, Q3, max]);
      categories.push(brand);

      console.log(`厂商: ${brand}, 数据:`, sorted);
    } else {
      console.warn(`厂商 ${brand} 的价格数据为空或无效`);
    }
  }

  // 配置 ECharts
  const option = {
    title: {
      text: '各厂商新车含税价箱线图',
    },
    tooltip: {
      trigger: 'item',
       
      formatter: function (params) {
        console.log(params.value);
        // eslint-disable-next-line
        const [_,min,Q1, median, Q3, max] = params.value;
        return `
          最小值: ${min}<br>
          Q1: ${Q1}<br>
          中位数: ${median}<br>
          Q3: ${Q3}<br>
          最大值: ${max}
        `;
      },
    },
    yAxis: {
      type: 'category',
      data: categories,
      name: '厂商',
    },
    xAxis: {
          type: 'value',
          name: '新车含税价',
          min: 0,  // 设置最小值
          max: 1000000,  // 设置最大值
          interval: 500000,  // 设置坐标轴间隔
        },
    series: [
      {
        name: '新车含税价',
        type: 'boxplot',
        data: boxplotData,
      },
    ],
  };

  myChart.setOption(option);
},



    // 更新饼图
    updatePieChart(myChart) {
      const categories = this.pieData.map(item => item['厂商']);
      const values = this.pieData.map(item => parseInt(item['数量']));

      const option = {
        title: {
          text: '二手车市场中汽车品牌饼图',
          
          
        },
        tooltip: {
          trigger: 'item',
          formatter: '{a} <br/>{b} : {c} ({d}%)'
        },
        legend: {
          type: 'scroll',
          orient: 'vertical',
          right: 10,
          top: 20,
          bottom: 20,
          data: categories
        },
        series: [
          {
            name: '姓名',
            type: 'pie',
            radius: '55%',
            center: ['50%', '50%'],
            data: categories.map((category, index) => ({
              name: category,
              value: values[index]
            })),
            emphasis: {
              itemStyle: {
                shadowBlur: 10,
                shadowOffsetX: 0,
                shadowColor: 'rgba(0, 0, 0, 0.5)'
              }
            }
          }
        ]
      };

      myChart.setOption(option);
    },

    // 获取四分位数 Q1
    getQ1(data) {
      const sortedData = [...data].sort((a, b) => a - b);
      const mid = Math.floor(sortedData.length / 2);
      return this.calculateMedian(sortedData.slice(0, mid));
    },

    // 获取四分位数 Q3
    getQ3(data) {
      const sortedData = [...data].sort((a, b) => a - b);
      const mid = Math.floor(sortedData.length / 2);
      return this.calculateMedian(sortedData.slice(mid));
    },

    // 获取中位数
    getMedian(data) {
      const sortedData = [...data].sort((a, b) => a - b);
      const mid = Math.floor(sortedData.length / 2);
      return sortedData.length % 2 === 0
        ? (sortedData[mid - 1] + sortedData[mid]) / 2
        : sortedData[mid];
    },

    // 计算中位数
    calculateMedian(data) {
      const mid = Math.floor(data.length / 2);
      return data.length % 2 === 0
        ? (data[mid - 1] + data[mid]) / 2
        : data[mid];
    },

    // 获取当前数据范围
    getPageData() {
      return this.rawData.slice(0, 150);  // 获取前50行数据
    }
  }
};
</script>

<style scoped>
/* 定义flex布局容器 */
.home {
  display: flex;
  height: 150vh; /* 设置整体高度为 150% 的视口高度 */
}

.flex-container {
  display: flex;
  height: 100%; /* 保持容器高度填满父容器 */
  width: 100%; /* 保持宽度不变 */
}

.flex-item {
  flex: 1;  /* 保持横向宽度不变，平分容器的空间 */
}

.left {
  width: 50%; /* 左侧占 50% 宽度 */
}

.right {
  width: 50%; /* 右侧占 50% 宽度 */
  display: flex;
  flex-direction: column; /* 设置为垂直排列 */
}

.right-item {
  flex: 1; /* 右侧每部分平分空间 */
}

/* 对右半部分的高度进行分割 */
.right-top {
  height: 50%; /* 上部分（饼图）占右半区域的一半 */
}

.right-bottom {
  height: 50%; /* 下部分（折线图）占右半区域的另一半 */
}

#chart, #leftChart, #pieChart {
  width: 90%; /* 图表宽度为容器宽度的 90% */
  height: 90%; /* 图表高度为容器高度的 90% */
  
}

</style>
