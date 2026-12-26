<template>
  <div class="chart-container">
    <div class="season-selector">
      <span>Season:</span>
      <select v-model="selectedSeason" @change="updateChart">
        <option v-for="season in seasons" :key="season" :value="season">{{ season }}</option>
      </select>
    </div>
    <div id="bar-chart" style="width: 100%; height: 500px;"></div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick, watch } from 'vue';
import * as echarts from 'echarts';

const chart = ref(null);
const seasons = ref(['2019/20', '2020/21', '2021/22', '2022/23', '2023/24']);
const selectedSeason = ref('2021/22');

// 模拟数据 - 实际应用中可以从API获取
const teamsData = {
  '2021/22': [
    { team: 'Manchester United', attack: 90, defense: 75 },
    { team: 'Liverpool', attack: 88, defense: 82 },
    { team: 'Chelsea', attack: 80, defense: 85 },
    { team: 'Manchester City', attack: 92, defense: 88 },
    { team: 'Arsenal', attack: 76, defense: 72 },
    { team: 'Tottenham', attack: 75, defense: 70 },
    { team: 'Leicester City', attack: 74, defense: 68 },
    { team: 'Bayern Munich', attack: 95, defense: 85 },
    { team: 'Borussia Dortmund', attack: 85, defense: 70 },
    { team: 'RB Leipzig', attack: 78, defense: 75 },
    { team: 'Barcelona', attack: 85, defense: 78 },
    { team: 'Real Madrid', attack: 87, defense: 82 },
    { team: 'Atletico Madrid', attack: 75, defense: 88 },
    { team: 'Sevilla', attack: 72, defense: 75 },
    { team: 'PSG', attack: 90, defense: 78 },
    { team: 'Juventus', attack: 80, defense: 83 },
    { team: 'Inter Milan', attack: 82, defense: 80 },
    { team: 'AC Milan', attack: 78, defense: 75 },
    { team: 'Napoli', attack: 75, defense: 72 },
    { team: 'Ajax', attack: 88, defense: 75 },
    { team: 'Benfica', attack: 76, defense: 72 },
    { team: 'Porto', attack: 74, defense: 73 },
    { team: 'Lyon', attack: 72, defense: 70 },
    { team: 'Marseille', attack: 70, defense: 68 },
    { team: 'Los Angeles FC', attack: 79, defense: 72 },
    { team: 'New York City FC', attack: 77, defense: 73 },
    { team: 'Seattle Sounders', attack: 75, defense: 74 },
    { team: 'Toronto FC', attack: 76, defense: 71 },
    { team: 'Atlanta United', attack: 78, defense: 70 },
    { team: 'LA Galaxy', attack: 76, defense: 68 },
    { team: 'Boca Juniors', attack: 77, defense: 75 },
    { team: 'River Plate', attack: 78, defense: 74 },
    { team: 'Flamengo', attack: 80, defense: 75 },
    { team: 'Palmeiras', attack: 79, defense: 76 },
    { team: 'Santos', attack: 76, defense: 73 },
    { team: 'Monterrey', attack: 75, defense: 72 },
    { team: 'Cruz Azul', attack: 74, defense: 76 },
    { team: 'America', attack: 73, defense: 74 },
    { team: 'Chivas', attack: 72, defense: 71 },
    { team: 'Beijing Guoan', attack: 70, defense: 72 }
  ],
  '2020/21': [
    { team: 'Manchester United', attack: 87, defense: 73 },
    { team: 'Liverpool', attack: 85, defense: 80 },
    { team: 'Chelsea', attack: 78, defense: 82 },
    // 更多数据...
  ],
  // 其他赛季数据...
};

onMounted(() => {
  initChart();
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
  nextTick(() => {
    chart.value = echarts.init(document.getElementById('bar-chart'));
    updateChart();
    window.addEventListener('resize', handleResize);
  });
};

const updateChart = () => {
  if (!chart.value) return;

  const data = teamsData[selectedSeason.value] || [];

  // 对数据排序（可选）
  data.sort((a, b) => a.team.localeCompare(b.team));

  const teams = data.map(item => item.team);
  const attackScores = data.map(item => item.attack);
  const defenseScores = data.map(item => item.defense);

  const option = {
    backgroundColor: '#f0f8ff', // 浅蓝色背景
    title: {
      text: `Attack vs Defense Scores for Teams in ${selectedSeason.value}`,
      left: 'center',
      top: 10,
      textStyle: {
        fontSize: 18,
        color: '#333',
        fontWeight: 'normal'
      }
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      },
      formatter: function (params) {
        let result = `<div style="font-weight:bold;margin-bottom:5px;">${params[0].name}</div>`;
        params.forEach(param => {
          const color = param.seriesName === 'Attack Score' ? '#1e51b3' : '#d93025';
          result += `<div style="display:flex;align-items:center;margin-bottom:3px;">
                    <span style="display:inline-block;width:10px;height:10px;background-color:${color};margin-right:5px;border-radius:50%;"></span>
                    <span>${param.seriesName}: <strong>${param.value}</strong></span>
                  </div>`;
        });
        return result;
      }
    },
    legend: {
      data: ['Attack Score', 'Defense Score'],
      top: 40,
      right: 'right',
      textStyle: {
        color: '#555'
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '20%', // 为倾斜的标签腾出空间
      top: '80px',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: teams,
      axisLine: {
        lineStyle: {
          color: '#999'
        }
      },
      axisLabel: {
        interval: 0,
        rotate: 45, // 标签倾斜45度
        fontSize: 10,
        color: '#333',
        margin: 15
      },
      axisTick: {
        alignWithLabel: true
      }
    },
    yAxis: {
      type: 'value',
      name: 'Score',
      min: 0,
      max: 100,
      axisLine: {
        lineStyle: {
          color: '#999'
        }
      },
      axisLabel: {
        color: '#666'
      },
      splitLine: {
        lineStyle: {
          type: 'dashed',
          color: '#ddd'
        }
      }
    },
    series: [
      {
        name: 'Attack Score',
        type: 'bar',
        data: attackScores,
        barWidth: '15px',
        barGap: 0,
        itemStyle: {
          color: '#1e51b3' // 蓝色代表进攻得分
        },
        emphasis: {
          itemStyle: {
            color: '#2b6ad8'
          }
        }
      },
      {
        name: 'Defense Score',
        type: 'bar',
        data: defenseScores,
        barWidth: '15px',
        itemStyle: {
          color: '#d93025' // 红色代表防守得分
        },
        emphasis: {
          itemStyle: {
            color: '#f44336'
          }
        }
      }
    ]
  };

  chart.value.setOption(option);
};

watch(selectedSeason, (newValue) => {
  updateChart();
});
</script>

<style scoped>
.chart-container {
  width: 100%;
  padding: 15px;
  background-color: #f0f8ff;
}

.season-selector {
  display: flex;
  align-items: center;
  margin-bottom: 15px;
  padding: 0 15px;
}

.season-selector span {
  margin-right: 10px;
  font-weight: 500;
  color: #333;
}

.season-selector select {
  padding: 8px 10px;
  border: 1px solid #ccc;
  border-radius: 4px;
  background-color: white;
  width: 120px;
  font-size: 14px;
  cursor: pointer;
}
</style>
