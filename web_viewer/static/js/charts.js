/**
 * 图表相关JavaScript - 使用Chart.js
 */

let typeChart = null;

/**
 * 创建问题类型分布图表
 * @param {Object} issuesByType - 问题类型统计数据
 */
function createTypeChart(issuesByType) {
    const ctx = document.getElementById('typeChart');
    if (!ctx) return;
    
    // 如果已有图表实例，先销毁
    if (typeChart) {
        typeChart.destroy();
    }
    
    // 准备数据
    const labels = [];
    const data = [];
    const colors = {
        'error': '#dc3545',
        'fatal': '#721c24',
        'warning': '#ffc107',
        'refactor': '#17a2b8',
        'convention': '#6c757d',
        'information': '#28a745'
    };
    
    const typeLabels = {
        'error': '错误 (E)',
        'fatal': '致命 (F)',
        'warning': '警告 (W)',
        'refactor': '重构 (R)',
        'convention': '规范 (C)',
        'information': '信息 (I)'
    };
    
    Object.keys(issuesByType).forEach(type => {
        const count = issuesByType[type] || 0;
        if (count > 0) {
            labels.push(typeLabels[type] || type);
            data.push(count);
        }
    });
    
    // 如果没有任何数据，显示提示
    if (data.length === 0) {
        ctx.parentElement.innerHTML = '<p class="empty">暂无数据</p>';
        return;
    }
    
    // 创建图表
    typeChart = new Chart(ctx, {
        type: 'pie',
        data: {
            labels: labels,
            datasets: [{
                label: '问题数量',
                data: data,
                backgroundColor: labels.map(label => {
                    // 从标签中提取类型
                    const type = Object.keys(typeLabels).find(key => typeLabels[key] === label) || 'information';
                    return colors[type] || colors.information;
                }),
                borderWidth: 2,
                borderColor: '#fff'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    position: 'right',
                    labels: {
                        padding: 15,
                        font: {
                            size: 14
                        }
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const label = context.label || '';
                            const value = context.parsed || 0;
                            const total = context.dataset.data.reduce((a, b) => a + b, 0);
                            const percentage = ((value / total) * 100).toFixed(1);
                            return `${label}: ${value} (${percentage}%)`;
                        }
                    }
                }
            }
        }
    });
}

