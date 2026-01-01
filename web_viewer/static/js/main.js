/**
 * 主JavaScript文件 - 通用功能
 */

// 工具函数：格式化时间
function formatTimestamp(timestamp) {
    if (!timestamp) return '-';
    try {
        const date = new Date(timestamp);
        return date.toLocaleString('zh-CN');
    } catch {
        return timestamp;
    }
}

// 工具函数：格式化持续时间
function formatDuration(seconds) {
    if (!seconds) return '-';
    if (seconds < 1) {
        return (seconds * 1000).toFixed(0) + ' ms';
    }
    return seconds.toFixed(2) + ' s';
}

// 工具函数：HTML转义
function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// 页面加载完成后的初始化
document.addEventListener('DOMContentLoaded', function() {
    // 可以在这里添加全局初始化代码
    console.log('Mini Code Doctor Web Viewer loaded');
});

