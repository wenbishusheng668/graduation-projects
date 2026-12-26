<template>
  <div class="chart-container">
    <div id="attack-defense-chart" style="width: 100%; height: 380px;"></div>
    <button class="details-button" @click="toggleDetails">详情</button>

    <!-- 数据解读弹窗 -->
    <div class="details-modal" v-if="showDetails">
      <div class="details-modal-content">
        <div class="details-header">
          <h3>马德里克鲁兹蓝队: 表现分析</h3>
          <span class="close-button" @click="toggleDetails">&times;</span>
        </div>
        <div class="details-body">
          <h4>关键观察:</h4>
          <ul>
            <li>
              <strong>进攻趋势:</strong> 球队的进攻得分在各赛季之间在66到77分之间波动，从2015年到2023年略有下降趋势。
            </li>
            <li>
              <strong>防守趋势:</strong> 防守表现相对稳定，得分在62到70之间，在2021/22赛季显示出适度提升。
            </li>
            <li>
              <strong>最佳赛季:</strong> 2015/16赛季拥有最高的进攻得分(77分)，而2021/22赛季拥有最强的防守表现(70分)。
            </li>
            <li>
              <strong>挑战时期:</strong> 2020/21赛季显示出最低的进攻得分(66分)，表明球队在进攻端遇到困难。
            </li>
            <li>
              <strong>平衡性:</strong> 近几个赛季进攻和防守得分之间的差距有所缩小，表明球队采取了更加平衡的战术方针。
            </li>
            <li>
              <strong>近期改善:</strong> 2023/24赛季与前一赛季相比，进攻得分有所恢复(72分)。
            </li>
          </ul>

          <h4>赛季详细分析:</h4>
          <table class="details-table">
            <thead>
              <tr>
                <th>赛季</th>
                <th>进攻得分</th>
                <th>防守得分</th>
                <th>表现总结</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(season, index) in seasons" :key="season">
                <td>{{ season }}</td>
                <td>{{ attackScores[index] }}</td>
                <td>{{ defenseScores[index] }}</td>
                <td>{{ getSeasonSummary(index) }}</td>
              </tr>
            </tbody>
          </table>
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

const seasons = ['2015/16', '2016/17', '2017/18', '2018/19', '2019/20',
                '2020/21', '2021/22', '2022/23', '2023/24'];

const attackScores = [77, 71, 75.2, 75, 72.5, 66, 70.5, 67, 72];
const defenseScores = [65, 62, 68, 69.5, 68, 65, 70, 63, 68];

const toggleDetails = () => {
  showDetails.value = !showDetails.value;
};

const getSeasonSummary = (index) => {
  const attackScore = attackScores[index];
  const defenseScore = defenseScores[index];

  // 创建每个赛季的简短总结（中文）
  const summaries = [
    "强劲的进攻表现，防守表现适中。球队专注于进攻策略。",
    "进攻和防守都略微走弱的平衡表现。",
    "良好的进攻效率，防守能力有所提高。",
    "持续强劲的进攻，防守比上一赛季略有改善。",
    "进攻产出逐渐下降，防守保持稳定。",
    "具有挑战性的赛季，进攻产出最低，防守维持在前一水平。",
    "采取平衡策略，所有赛季中防守表现最佳。",
    "进攻效率有所挣扎，防守也有所削弱。",
    "状态回归，进攻有所改善，防守维持在良好水平。"
  ];

  return summaries[index];
};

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

const initChart = () => {
  chart.value = echarts.init(document.getElementById('attack-defense-chart'));

  const option = {
    backgroundColor: '#f8f9fa',
    title: {
      text: '马德里克鲁兹蓝队: 进攻与防守得分',
      left: 'center',
      top: 10,
      textStyle: {
        fontSize: 18,
        fontWeight: 'bold',
        color: '#333'
      }
    },
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(255, 255, 255, 0.9)',
      borderColor: '#ccc',
      borderWidth: 1,
      textStyle: {
        color: '#333'
      },
      formatter: function (params) {
        let result = `<div style="font-weight:bold;margin-bottom:5px;">${params[0].name}</div>`;
        params.forEach(param => {
          const color = param.seriesName === '进攻得分' ? '#1e88e5' : '#e53935';
          result += `<div style="display:flex;align-items:center;margin-bottom:3px;">
                      <span style="display:inline-block;width:10px;height:10px;background-color:${color};margin-right:5px;border-radius:50%;"></span>
                      <span>${param.seriesName}: <strong>${param.value}</strong></span>
                    </div>`;
        });
        return result;
      }
    },
    legend: {
      data: ['进攻得分', '防守得分'],
      top: 40,
      icon: 'circle',
      itemWidth: 10,
      itemHeight: 10,
      textStyle: {
        color: '#555'
      }
    },
    grid: {
      left: '5%',
      right: '5%',
      bottom: '8%',
      top: '80px',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: seasons,
      axisLine: {
        lineStyle: {
          color: '#ccc'
        }
      },
      axisLabel: {
        color: '#666',
        fontSize: 11,
        interval: 0
      }
    },
    yAxis: {
      type: 'value',
      min: 60,
      max: 80,
      axisLine: {
        show: false
      },
      axisLabel: {
        color: '#666',
        formatter: '{value}'
      },
      splitLine: {
        lineStyle: {
          color: '#eee',
          type: 'dashed'
        }
      }
    },
    series: [
      {
        name: '进攻得分',
        type: 'line',
        data: attackScores,
        symbol: 'circle',
        symbolSize: 8,
        itemStyle: {
          color: '#1e88e5',
          borderWidth: 2,
          borderColor: '#fff'
        },
        lineStyle: {
          width: 3,
          color: '#1e88e5'
        },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(30, 136, 229, 0.7)' },
              { offset: 0.7, color: 'rgba(30, 136, 229, 0.1)' },
              { offset: 1, color: 'rgba(30, 136, 229, 0.0)' }
            ]
          }
        },
        smooth: true,
        emphasis: {
          itemStyle: {
            shadowBlur: 10,
            shadowColor: 'rgba(30, 136, 229, 0.5)'
          }
        }
      },
      {
        name: '防守得分',
        type: 'line',
        data: defenseScores,
        symbol: 'circle',
        symbolSize: 8,
        itemStyle: {
          color: '#e53935',
          borderWidth: 2,
          borderColor: '#fff'
        },
        lineStyle: {
          width: 3,
          color: '#e53935'
        },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(229, 57, 53, 0.7)' },
              { offset: 0.7, color: 'rgba(229, 57, 53, 0.1)' },
              { offset: 1, color: 'rgba(229, 57, 53, 0.0)' }
            ]
          }
        },
        smooth: true,
        emphasis: {
          itemStyle: {
            shadowBlur: 10,
            shadowColor: 'rgba(229, 57, 53, 0.5)'
          }
        }
      }
    ]
  };

  chart.value.setOption(option);

  // 响应式调整
  window.addEventListener('resize', handleResize);
};
</script>

<style scoped>
.chart-container {
  width: 100%;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
  background-color: #f8f9fa;
  padding: 15px;
  margin: 10px 0;
  position: relative;
}

/* 详情按钮样式 */
.details-button {
  position: absolute;
  top: 10px;
  right: 15px;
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

.details-table {
  width: 100%;
  border-collapse: collapse;
  margin-top: 15px;
}

.details-table th, .details-table td {
  padding: 10px;
  text-align: left;
  border-bottom: 1px solid #eee;
}

.details-table th {
  background-color: #f5f5f5;
  font-weight: 500;
  color: #444;
}

.details-table tr:hover {
  background-color: #f9f9f9;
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

  .details-table {
    font-size: 14px;
  }
}
</style>
