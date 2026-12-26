<template>
  <div class="chart-container">
    <div id="radar-chart" style="width: 100%; height: 600px;"></div>
    <button class="details-button" @click="toggleDetails">详情</button>

    <!-- 数据解读弹窗 -->
    <div class="details-modal" v-if="showDetails">
      <div class="details-modal-content">
        <div class="details-header">
          <h3>东京桑托斯: 表现分析</h3>
          <span class="close-button" @click="toggleDetails">&times;</span>
        </div>
        <div class="details-body">
          <h4>整体表现评估:</h4>
          <ul>
            <li>
              <strong>进攻得分 (85/100):</strong> 球员在攻击端表现出色，擅长创造机会并为球队带来威胁。
            </li>
            <li>
              <strong>进球数量 (90/100):</strong> 在这方面表现极为优秀，是球队的主要得分手。
            </li>
            <li>
              <strong>失球数量 (70/100):</strong> 在防守方面有一定能力，但仍有提升空间。
            </li>
            <li>
              <strong>比赛胜率 (75/100):</strong> 良好的胜率表明球员能够有效地为球队贡献胜利。
            </li>
            <li>
              <strong>防守得分 (80/100):</strong> 展现出较强的防守意识和能力，是一名全面型球员。
            </li>
          </ul>

          <h4>优势与不足:</h4>
          <p><strong>主要优势:</strong> 进攻端的表现尤为突出，尤其是在进球数量方面，表明球员具有出色的终结能力。</p>
          <p><strong>待改进领域:</strong> 在失球控制方面有进步空间，防守意识和参与度可以进一步提高。</p>

          <h4>综合评价:</h4>
          <p>东京桑托斯展现出全面且优秀的表现，尤其擅长进攻。作为一名既能得分又能防守的全能型球员，他为球队提供了多方面的贡献。总体来看，他是一名非常有价值的球员，特别是在需要进攻火力的比赛中。</p>
        </div>
      </div>
    </div>
    <div class="overlay" v-if="showDetails" @click="toggleDetails"></div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick } from 'vue';
import * as echarts from 'echarts';

const chart = ref(null);
const showDetails = ref(false);

onMounted(() => {
  nextTick(() => {
    initChart();
  });
});

onUnmounted(() => {
  if (chart.value) {
    chart.value.dispose();
    window.removeEventListener('resize', handleResize);
  }
});

const handleResize = () => {
  chart.value && chart.value.resize();
};

const toggleDetails = () => {
  showDetails.value = !showDetails.value;
};

const initChart = () => {
  chart.value = echarts.init(document.getElementById('radar-chart'));

  const option = {
    backgroundColor: '#ffffff',
    title: {
      text: "东京桑托斯的表现雷达图 (赛季平均)",
      left: 'center',
      top: 20,
      textStyle: {
        fontSize: 18,
        fontWeight: 'normal',
        color: '#333'
      }
    },
    grid: {
      top: 50,
      bottom: 30,
      left: 30,
      right: 30
    },
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(255, 255, 255, 0.9)',
      borderColor: '#ccc',
      borderWidth: 1,
      textStyle: {color: '#333'},
      formatter: function (params) {
        return `<div style="font-weight:bold;margin-bottom:5px;">${params.name}</div>
                <div>${params.marker} ${params.name}: ${params.value}</div>`;
      }
    },
    radar: {
      center: ['50%', '55%'],
      radius: '70%', // 增大雷达图半径
      shape: 'polygon',
      indicator: [
        {name: '进攻得分', max: 100, color: '#666'},
        {name: '进球数量', max: 100, color: '#666'},
        {name: '失球数量', max: 100, color: '#666'},
        {name: '比赛胜率', max: 100, color: '#666'},
        {name: '防守得分', max: 100, color: '#666'}
      ],
      splitNumber: 5,
      axisNameGap: 15,
      splitLine: {
        lineStyle: {
          color: 'rgba(211, 211, 211, 0.6)',
          width: 1
        }
      },
      splitArea: {
        show: true,
        areaStyle: {
          color: ['rgba(250, 250, 250, 0.3)', 'rgba(240, 240, 240, 0.3)']
        }
      },
      axisLine: {
        lineStyle: {
          color: 'rgba(211, 211, 211, 0.6)'
        }
      },
      axisName: {
        formatter: '{value}',
        color: '#666',
        fontSize: 14
      }
    },
    series: [
      {
        name: '东京桑托斯表现',
        type: 'radar',
        data: [
          {
            value: [85, 90, 70, 75, 80],
            name: '表现指标',
            symbol: 'circle',
            symbolSize: 10,
            lineStyle: {
              color: 'rgba(65, 105, 225, 0.9)',
              width: 3
            },
            areaStyle: {
              color: {
                type: 'linear',
                x: 0,
                y: 0,
                x2: 1,
                y2: 1,
                colorStops: [
                  {
                    offset: 0,
                    color: 'rgba(65, 105, 225, 0.7)'
                  },
                  {
                    offset: 1,
                    color: 'rgba(65, 105, 225, 0.2)'
                  }
                ]
              }
            },
            itemStyle: {
              color: 'rgba(65, 105, 225, 0.9)',
              borderColor: '#fff',
              borderWidth: 2
            },
            emphasis: {
              lineStyle: {
                width: 4
              },
              itemStyle: {
                shadowBlur: 10,
                shadowColor: 'rgba(0, 0, 0, 0.3)'
              }
            }
          }
        ]
      }
    ]
  };

  chart.value.setOption(option);

  window.addEventListener('resize', handleResize);
};
</script>

<style scoped>
.chart-container {
  width: 100%;
  height: 100%;
  padding: 0;
  margin: 0;
  background-color: #fff;
  position: relative;
}

/* 详情按钮样式 */
.details-button {
  position: absolute;
  top: 20px;
  right: 20px;
  padding: 4px 12px;
  border-radius: 4px;
  background-color: #f0f0f0;
  border: 1px solid #ddd;
  cursor: pointer;
  font-size: 14px;
  color: #555;
  z-index: 10;
  transition: background-color 0.2s;
}

.details-button:hover {
  background-color: #e0e0e0;
}

/* 数据解读弹窗样式 */
.details-modal {
  position: fixed;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 80%;
  max-width: 800px;
  max-height: 90vh;
  overflow-y: auto;
  background-color: white;
  border-radius: 8px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
  z-index: 1001;
}

.details-modal-content {
  padding: 0;
}

.details-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 20px;
  border-bottom: 1px solid #eee;
  background-color: #f8f9fa;
  border-radius: 8px 8px 0 0;
}

.details-header h3 {
  margin: 0;
  color: #333;
  font-size: 18px;
  font-weight: 500;
}

.close-button {
  font-size: 24px;
  font-weight: bold;
  cursor: pointer;
  color: #666;
}

.close-button:hover {
  color: #333;
}

.details-body {
  padding: 20px;
}

.details-body h4 {
  margin-top: 0;
  margin-bottom: 12px;
  color: #444;
  font-size: 16px;
}

.details-body ul {
  padding-left: 20px;
  margin-bottom: 20px;
}

.details-body li {
  margin-bottom: 8px;
  line-height: 1.5;
}

.details-body p {
  margin: 0 0 15px 0;
  line-height: 1.5;
}

/* 遮罩层 */
.overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(0, 0, 0, 0.5);
  z-index: 1000;
}

@media screen and (max-width: 768px) {
  .details-modal {
    width: 95%;
  }
}
</style>z`
