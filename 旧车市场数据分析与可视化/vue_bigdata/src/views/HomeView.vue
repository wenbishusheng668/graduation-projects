<template>
  <div class="home">
    <div id="chart" style="width: 100%; height: 600px;"></div>
  </div>
</template>

<script>
import * as echarts from 'echarts';
import $ from 'jquery'; // 如果需要用到 jQuery

export default {
  name: 'HomeView',
  mounted() {
    // 初始化图表
    const chartDom = document.getElementById('chart');
    const myChart = echarts.init(chartDom);

    // 定义数据源路径
    const ROOT_PATH = 'https://echarts.apache.org/examples';

    // 获取数据并生成图表
    $.get(`${ROOT_PATH}/data/asset/data/life-expectancy-table.json`, (_rawData) => {
      this.runChart(myChart, _rawData);
    });
  },
  methods: {
    runChart(myChart, _rawData) {
      const countries = [
        'Finland',
        'France',
        'Germany',
        'Iceland',
        'Norway',
        'Poland',
        'Russia',
        'United Kingdom',
      ];
      const datasetWithFilters = [];
      const seriesList = [];

      echarts.util.each(countries, function (country) {
        var datasetId = 'dataset_' + country;
        datasetWithFilters.push({
          id: datasetId,
          fromDatasetId: 'dataset_raw',
          transform: {
            type: 'filter',
            config: {
              and: [
                { dimension: 'Year', gte: 1950 },
                { dimension: 'Country', '=': country },
              ],
            },
          },
        });
        seriesList.push({
          type: 'line',
          datasetId: datasetId,
          showSymbol: false,
          name: country,
          endLabel: {
            show: true,
            formatter: function (params) {
              return params.value[3] + ': ' + params.value[0];
            },
          },
          labelLayout: {
            moveOverlap: 'shiftY',
          },
          emphasis: {
            focus: 'series',
          },
          encode: {
            x: 'Year',
            y: 'Income',
            label: ['Country', 'Income'],
            itemName: 'Year',
            tooltip: ['Income'],
          },
        });
      });

      const option = {
        animationDuration: 10000,
        dataset: [
          {
            id: 'dataset_raw',
            source: _rawData,
          },
          ...datasetWithFilters,
        ],
        title: {
          text: 'Income of Germany and France since 1950',
        },
        tooltip: {
          order: 'valueDesc',
          trigger: 'axis',
        },
        xAxis: {
          type: 'category',
          nameLocation: 'middle',
        },
        yAxis: {
          name: 'Income',
        },
        grid: {
          right: 140,
        },
        series: seriesList,
      };

      myChart.setOption(option);
    },
  },
};
</script>

<style scoped>
#chart {
  width: 100%;
  height: 600px;
}
</style>
