<script setup>
import { ref, onMounted } from 'vue';
import VChart from '@visactor/vchart';

const chartRef = ref(null);
const showDetailsModal = ref(false);

// 详细信息内容
const detailContent = ref({
  title: '欧洲足球五大联赛冠亚军攻防能力分析',
  sections: [
    {
      heading: '研究概述',
      content: '本分析基于Python数据处理技术，对2018-2023赛季欧洲五大联赛冠亚军球队的进攻与防守能力进行了对比分析，揭示了顶级球队攻防表现的关键特征。'
    },
    {
      heading: '数据解读',
      content: [
        '冠军球队在进攻和防守两方面通常都表现优异，尤其在进球效率方面',
        '亚军球队的防守指标与冠军相近，但进攻效率存在明显差距',
        '英超冠亚军球队整体攻防数据领先其他联赛',
        '西甲冠军球队控球率和传球成功率指标优势显著'
      ]
    },
    {
      heading: '联赛冠亚军对比 (2022-2023赛季)',
      content: [
        '英超冠军(曼城): 进攻指数94.5，防守指数87.8',
        '英超亚军(阿森纳): 进攻指数88.2，防守指数85.4',
        '西甲冠军(巴塞罗那): 进攻指数83.7，防守指数84.6',
        '西甲亚军(皇家马德里): 进攻指数81.3，防守指数82.5',
        '德甲冠军(拜仁慕尼黑): 进攻指数91.2，防守指数83.3',
        '德甲亚军(多特蒙德): 进攻指数84.7，防守指数78.9'
      ]
    },
    {
      heading: '球队攻防特点',
      content: [
        '英超冠军球队: 高强度压迫与快速反击相结合，进球效率高',
        '西甲冠军球队: 控球率和传球成功率领先，防守组织严密',
        '德甲冠军球队: 高位逼抢与快速进攻转换，射门次数多',
        '意甲冠军球队: 防守反击策略明显，防守效率高',
        '法甲冠军球队: 依靠个人能力突破，进球效率相对较低'
      ]
    }
  ]
});

onMounted(() => {
  if (chartRef.value) {
    const spec = {
      type: 'bar',
      title: {
        text: '五大联赛冠亚军攻防能力对比(2018-2023)',
        subtext: '基于进攻和防守指数',
        textStyle: {
          fontSize: 18,
          fill: '#333'
        }
      },
      data: {
        values: [
          {"season": "2022-2023", "league": "英超", "rank": "冠军", "type": "进攻", "score": 94.5},
          {"season": "2022-2023", "league": "英超", "rank": "冠军", "type": "防守", "score": 87.8},
          {"season": "2022-2023", "league": "英超", "rank": "亚军", "type": "进攻", "score": 88.2},
          {"season": "2022-2023", "league": "英超", "rank": "亚军", "type": "防守", "score": 85.4},

          {"season": "2022-2023", "league": "西甲", "rank": "冠军", "type": "进攻", "score": 83.7},
          {"season": "2022-2023", "league": "西甲", "rank": "冠军", "type": "防守", "score": 84.6},
          {"season": "2022-2023", "league": "西甲", "rank": "亚军", "type": "进攻", "score": 81.3},
          {"season": "2022-2023", "league": "西甲", "rank": "亚军", "type": "防守", "score": 82.5},

          {"season": "2022-2023", "league": "德甲", "rank": "冠军", "type": "进攻", "score": 91.2},
          {"season": "2022-2023", "league": "德甲", "rank": "冠军", "type": "防守", "score": 83.3},
          {"season": "2022-2023", "league": "德甲", "rank": "亚军", "type": "进攻", "score": 84.7},
          {"season": "2022-2023", "league": "德甲", "rank": "亚军", "type": "防守", "score": 78.9},

          {"season": "2022-2023", "league": "意甲", "rank": "冠军", "type": "进攻", "score": 82.3},
          {"season": "2022-2023", "league": "意甲", "rank": "冠军", "type": "防守", "score": 85.9},
          {"season": "2022-2023", "league": "意甲", "rank": "亚军", "type": "进攻", "score": 79.8},
          {"season": "2022-2023", "league": "意甲", "rank": "亚军", "type": "防守", "score": 81.2},

          {"season": "2022-2023", "league": "法甲", "rank": "冠军", "type": "进攻", "score": 87.6},
          {"season": "2022-2023", "league": "法甲", "rank": "冠军", "type": "防守", "score": 80.4},
          {"season": "2022-2023", "league": "法甲", "rank": "亚军", "type": "进攻", "score": 78.9},
          {"season": "2022-2023", "league": "法甲", "rank": "亚军", "type": "防守", "score": 77.6},

          {"season": "2021-2022", "league": "英超", "rank": "冠军", "type": "进攻", "score": 93.2},
          {"season": "2021-2022", "league": "英超", "rank": "冠军", "type": "防守", "score": 86.5},
          {"season": "2021-2022", "league": "英超", "rank": "亚军", "type": "进攻", "score": 89.7},
          {"season": "2021-2022", "league": "英超", "rank": "亚军", "type": "防守", "score": 85.1},

          {"season": "2021-2022", "league": "西甲", "rank": "冠军", "type": "进攻", "score": 85.6},
          {"season": "2021-2022", "league": "西甲", "rank": "冠军", "type": "防守", "score": 83.8},
          {"season": "2021-2022", "league": "西甲", "rank": "亚军", "type": "进攻", "score": 82.4},
          {"season": "2021-2022", "league": "西甲", "rank": "亚军", "type": "防守", "score": 81.9},

          {"season": "2021-2022", "league": "德甲", "rank": "冠军", "type": "进攻", "score": 90.8},
          {"season": "2021-2022", "league": "德甲", "rank": "冠军", "type": "防守", "score": 82.1},
          {"season": "2021-2022", "league": "德甲", "rank": "亚军", "type": "进攻", "score": 83.5},
          {"season": "2021-2022", "league": "德甲", "rank": "亚军", "type": "防守", "score": 79.6},

          {"season": "2020-2021", "league": "英超", "rank": "冠军", "type": "进攻", "score": 91.5},
          {"season": "2020-2021", "league": "英超", "rank": "冠军", "type": "防守", "score": 87.2},
          {"season": "2020-2021", "league": "英超", "rank": "亚军", "type": "进攻", "score": 86.8},
          {"season": "2020-2021", "league": "英超", "rank": "亚军", "type": "防守", "score": 84.3},

          {"season": "2020-2021", "league": "西甲", "rank": "冠军", "type": "进攻", "score": 84.5},
          {"season": "2020-2021", "league": "西甲", "rank": "冠军", "type": "防守", "score": 82.7},
          {"season": "2020-2021", "league": "西甲", "rank": "亚军", "type": "进攻", "score": 80.9},
          {"season": "2020-2021", "league": "西甲", "rank": "亚军", "type": "防守", "score": 80.5},

          {"season": "2020-2021", "league": "德甲", "rank": "冠军", "type": "进攻", "score": 89.4},
          {"season": "2020-2021", "league": "德甲", "rank": "冠军", "type": "防守", "score": 81.7},
          {"season": "2020-2021", "league": "德甲", "rank": "亚军", "type": "进攻", "score": 82.8},
          {"season": "2020-2021", "league": "德甲", "rank": "亚军", "type": "防守", "score": 78.4}
        ]
      },
      xField: ['season', 'league', 'rank'],
      yField: 'score',
      seriesField: 'type',
      isGroup: true,
      bar: {
        style: {
          fillOpacity: 0.85
        }
      },
      animationAppear: {
        duration: 200,
        delay: (datum, element, ctx, ...args) => {
          const {elementIndex} = ctx.VGRAMMAR_ANIMATION_PARAMETERS;
          return elementIndex * (200 + 50);
        }
      },
      legends: [{
        visible: true,
        position: 'middle',
        orient: 'bottom',
        title: {
          text: '能力指标'
        }
      }],
      axes: [
        {
          orient: 'bottom',
          label: {
            format: (value, datum) => {
              // 只展示联赛和排名，不展示赛季
              if (datum?.league && datum?.rank) {
                return `${datum.league}-${datum.rank}`;
              }
              return '';
            },
            autoRotate: true,
            autoHide: true
          }
        },
        {
          orient: 'left',
          label: {
            formatMethod: (val) => `${val}分`
          },
          title: {
            text: '能力指数'
          }
        }
      ],
      color: ['#FF6B3B', '#626681'],
      tooltip: {
        fields: ['season', 'league', 'rank', 'type', 'score'],
        formatter: (datum) => {
          return {
            name: `${datum.season} ${datum.league}${datum.rank}`,
            value: `${datum.type}指数: ${datum.score}`
          };
        }
      }
    };

    const vchart = new VChart(spec, {
      dom: chartRef.value,
      disableDirtyCheck: true
    });
    vchart.renderAsync();

    // 添加窗口resize监听
    window.addEventListener('resize', () => vchart.resize());
  }
});

// 切换详情弹窗
const toggleDetailsModal = () => {
  showDetailsModal.value = !showDetailsModal.value;
};
</script>

<template>
  <div class="dashboard">
    <div class="chart-header">
      <h1>足球冠亚军攻防能力分析</h1>
      <button @click="toggleDetailsModal" class="details-btn">
        查看详细分析
      </button>
    </div>

    <div class="chart-wrapper">
      <div ref="chartRef" class="chart-container"></div>
    </div>

    <!-- 详情弹窗 -->
    <div v-if="showDetailsModal" class="modal-overlay" @click.self="toggleDetailsModal">
      <div class="modal-container">
        <div class="modal-header">
          <h2>{{ detailContent.title }}</h2>
          <button @click="toggleDetailsModal" class="close-btn">✖</button>
        </div>

        <div class="modal-content">
          <div class="details-sections">
            <div v-for="(section, index) in detailContent.sections" :key="index" class="detail-section">
              <h3>{{ section.heading }}</h3>
              <div class="section-content">
                <template v-if="Array.isArray(section.content)">
                  <ul>
                    <li v-for="(item, itemIndex) in section.content" :key="">
                      {{ item }}
                    </li>
                  </ul>
                </template>
                <template v-else>
                  <p>{{ section.content }}</p>
                </template>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.dashboard {
  padding: 24px;
  background: #f5f7fa;
  height: 100%;
}

.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

h1 {
  text-align: center;
  margin: 0;
  color: #1a1a1a;
  font-size: 22px;
}

.details-btn {
  background-color: #4096ff;
  color: white;
  border: none;
  padding: 10px 20px;
  border-radius: 6px;
  cursor: pointer;
  transition: background-color 0.3s ease;
}

.details-btn:hover {
  background-color: #2a7be2;
}

.chart-wrapper {
  position: relative;
  height: 500px;
}

.chart-container {
  width: 100%;
  height: 100%;
}

.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 9999;
}

.modal-container {
  background-color: white;
  padding: 24px;
  border-radius: 6px;
  max-width: 800px;
  width: 100%;
  max-height: 80%;
  overflow-y: auto;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.close-btn {
  background-color: #4096ff;
  color: white;
  border: none;
  padding: 10px 20px;
  border-radius: 6px;
  cursor: pointer;
  transition: background-color 0.3s ease;
}

.close-btn:hover {
  background-color: #2a7be2;
}

.details-sections {
  margin-bottom: 24px;
}

.detail-section {
  margin-bottom: 24px;
}

.section-content {
      margin-bottom: 12px;

}
  .section-content ul {
    list-style: disc;
    margin-left: 20px;
  }
</style>
