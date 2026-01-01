/**
 * Pylint错误代码含义映射
 * 如果错误代码未在此映射中，将显示"未知类型"
 */

const ERROR_CODE_DESCRIPTIONS = {
    // Convention (C) - 代码规范
    'C0305': '尾随换行符问题 (Trailing newlines)',
    'C0301': '行过长 (Line too long)',
    'C0415': '导入语句不在顶层 (Import outside toplevel)',
    
    // Warning (W) - 警告
    'W1309': 'f-string中没有插值变量 (f-string without interpolation)',
    
    // Refactor (R) - 重构建议
    'R0903': '公共方法太少 (Too few public methods)',
    'R0913': '参数过多 (Too many arguments)',
    'R0914': '局部变量过多 (Too many local variables)',
    'R0917': '返回语句过多 (Too many return statements)',
    'R1702': '过多的嵌套块 (Too many nested blocks)',
    'R1705': '不必要的else (Unnecessary else)',
};

/**
 * 获取错误代码的含义描述
 * @param {string} code - 错误代码（如 'C0305'）
 * @returns {string} 错误代码的含义，如果未找到则返回"未知类型"
 */
function getErrorCodeDescription(code) {
    if (!code) return '未知类型';
    return ERROR_CODE_DESCRIPTIONS[code] || '未知类型';
}

/**
 * 获取错误类型的emoji
 * @param {string} type - 错误类型（error, warning, refactor, convention, information, fatal）
 * @returns {string} 对应的emoji
 */
function getErrorTypeEmoji(type) {
    const emojiMap = {
        'error': '❌',
        'fatal': '💥',
        'warning': '⚠️',
        'refactor': '🔧',
        'convention': '📋',
        'information': 'ℹ️',
    };
    return emojiMap[type] || '❓';
}

/**
 * 获取错误类型的显示名称（带emoji）
 * @param {string} type - 错误类型
 * @returns {string} 带emoji的类型名称
 */
function getErrorTypeDisplayName(type) {
    const emoji = getErrorTypeEmoji(type);
    const nameMap = {
        'error': '错误',
        'fatal': '致命',
        'warning': '警告',
        'refactor': '重构',
        'convention': '规范',
        'information': '信息',
    };
    const name = nameMap[type] || type;
    return `${emoji} ${name}`;
}

