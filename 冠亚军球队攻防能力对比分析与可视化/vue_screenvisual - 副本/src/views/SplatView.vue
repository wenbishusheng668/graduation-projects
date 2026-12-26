<template>
  <div class="chart-container">
    <div id="cluster-chart" style="width: 100%; height: 600px;"></div>
    <button class="details-button" @click="toggleDetails">详情</button>

    <!-- 数据解读弹窗 -->
    <div class="details-modal" v-if="showDetails">
      <div class="details-modal-content">
        <div class="details-header">
          <h3>球队进攻与防守得分聚类分析</h3>
          <span class="close-button" @click="toggleDetails">&times;</span>
        </div>
        <div class="details-body">
          <h4>聚类结果解读:</h4>
          <ul>
            <li>
              <strong>黄色/紫色聚类 (左下区域):</strong> 这些球队进攻和防守得分较低，表现为中等或较弱的球队。进攻得分在65-75分之间，防守得分在60-75分之间。这类球队通常处于联赛中下游位置。
            </li>
            <li>
              <strong>蓝绿色聚类 (右上区域):</strong> 这些球队进攻和防守能力都较强，具有高进攻得分(75-90分)和高防守得分(70-85分)。这类球队往往是联赛中的强队，经常争夺冠军位置。
            </li>
            <li>
              <strong>分界线:</strong> 在进攻得分约75分和防守得分约73分处有一条明显的分界线，将两个主要球队类型分离开来。
            </li>
          </ul>

          <h4>战术意义:</h4>
          <p><strong>强队特征:</strong> 顶级球队通常在进攻和防守两方面都表现出色，尤其是85分以上的进攻得分往往与较高的防守得分配合，形成全面的竞争力。</p>
          <p><strong>弱队改进方向:</strong> 处于左下聚类的球队如果想提升整体实力，应同时加强进攻和防守能力，特别是需要提高进攻得分以跨越75分的分界线。</p>

          <h4>数据分布特点:</h4>
          <p>数据显示联赛中存在明显的两级分化现象，顶级球队和中下游球队之间的实力差距较为明显，这可能表明联赛竞争格局相对固定。</p>

          <h4>应用价值:</h4>
          <p>此聚类分析可以帮助教练和管理层了解自己球队在联盟中的位置，确定合适的对手和合理的赛季目标。同时，它也为球队制定合适的引援和训练策略提供了参考依据。</p>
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

// 随机生成两个聚类的数据点
const generateClusterData = () => {
  // 聚类1: 左下方(黄色和紫色混合)
  const cluster1 = [];
  for (let i = 0; i < 800; i++) {
    const x = 65 + Math.random() * 12; // 进攻得分在65-77之间
    const y = 60 + Math.random() * 15; // 防守得分在60-75之间
    // 随机选择黄色或紫色
    const color = Math.random() > 0.5 ? '#ffd700' : '#800080';
    cluster1.push([x, y, color]);
  }

  // 聚类2: 右上方(蓝绿色)
  const cluster2 = [];
  for (let i = 0; i < 700; i++) {
    const x = 75 + Math.random() * 15; // 进攻得分在75-90之间
    const y = 70 + Math.random() * 15; // 防守得分在70-85之间
    cluster2.push([x, y, '#20b2aa']);
  }

  return [...cluster1, ...cluster2];
};

const initChart = () => {
  chart.value = echarts.init(document.getElementById('cluster-chart'));

  const data = generateClusterData();

  const option = {
    backgroundColor: '#ffffff',
    title: {
      text: '基于进攻和防守得分的球队聚类分析',
      left: 'center',
      top: 20,
      textStyle: {
        fontSize: 18,
        fontWeight: 'normal',
        color: '#333'
      }
    },
    grid: {
      top: 80,
      bottom: 60,
      left: 60,
      right: 40
    },
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(255, 255, 255, 0.9)',
      borderColor: '#ccc',
      borderWidth: 1,
      textStyle: { color: '#333' },
      formatter: function(params) {
        return `<div style="font-weight:bold;margin-bottom:5px;">球队数据</div>
                <div>进攻得分: ${params.data[0].toFixed(1)}</div>
                <div>防守得分: ${params.data[1].toFixed(1)}</div>`;
      }
    },
    xAxis: {
      type: 'value',
      name: '进攻得分',
      nameLocation: 'middle',
      nameGap: 30,
      min: 65,
      max: 90,
      splitLine: {
        lineStyle: {
          type: 'dashed',
          color: '#ddd'
        }
      },
      axisLine: {
        lineStyle: {
          color: '#999'
        }
      },
      axisLabel: {
        formatter: '{value}'
      }
    },
    yAxis: {
      type: 'value',
      name: '防守得分',
      nameLocation: 'middle',
      nameGap: 40,
      min: 60,
      max: 85,
      splitLine: {
        lineStyle: {
          type: 'dashed',
          color: '#ddd'
        }
      },
      axisLine: {
        lineStyle: {
          color: '#999'
        }
      }
    },
    series: [
      {
        name: '球队',
        type: 'scatter',
        symbolSize: 8,
        itemStyle: {
          color: function(params) {
            return params.data[2]; // 使用数据中的颜色值
          },
          opacity: 0.7,
          borderColor: '#fff',
          borderWidth: 1
        },
        emphasis: {
          itemStyle: {
            opacity: 1,
            borderWidth: 2,
            shadowBlur: 10,
            shadowColor: 'rgba(0, 0, 0, 0.3)'
          }
        },
        data: data.map(item => [item[0], item[1], item[2]])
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
</style>
