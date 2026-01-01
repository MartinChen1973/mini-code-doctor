"""结果聚合模块 - 聚合所有扫描结果并生成统计信息"""

from typing import List, Dict, Any
from collections import Counter, defaultdict


class ResultAggregator:
    """聚合扫描结果并生成统计信息"""

    def __init__(self, top_n: int = 10):
        """
        初始化结果聚合器

        Args:
            top_n: 返回Top N的文件和问题代码
        """
        self.top_n = top_n

    def aggregate(self, file_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        聚合所有文件的分析结果

        Args:
            file_results: 文件分析结果列表

        Returns:
            聚合后的结果字典
        """
        # 初始化统计
        total_issues = 0
        issues_by_type = defaultdict(int)
        issues_by_code = Counter()
        file_issue_counts = []

        # 处理每个文件的结果
        files_data = []
        for file_result in file_results:
            file_path = file_result.get('path', '')
            issues = file_result.get('issues', [])
            stats = file_result.get('stats', {})

            # 如果有错误，跳过统计但保留错误信息
            if 'error' in file_result:
                files_data.append({
                    'path': file_path,
                    'error': file_result['error'],
                    'issues': [],
                    'stats': {'total_issues': 0, 'issues_by_type': {}}
                })
                continue

            # 统计问题
            file_issue_count = len(issues)
            total_issues += file_issue_count

            # 按类型统计
            file_issues_by_type = stats.get('issues_by_type', {})
            for issue_type, count in file_issues_by_type.items():
                issues_by_type[issue_type] += count

            # 按代码统计
            for issue in issues:
                issue_code = issue.get('code', '')
                if issue_code:
                    issues_by_code[issue_code] += 1

            # 记录文件问题数量（用于排序）
            if file_issue_count > 0:
                file_issue_counts.append({
                    'path': file_path,
                    'issue_count': file_issue_count
                })

            # 构建文件数据
            files_data.append({
                'path': file_path,
                'issues': issues,
                'stats': stats
            })

        # 获取问题最多的文件
        file_issue_counts.sort(key=lambda x: x['issue_count'], reverse=True)
        top_files_by_issues = file_issue_counts[:self.top_n]

        # 获取最常见的问题代码
        top_issues_by_code = dict(issues_by_code.most_common(self.top_n))

        # 构建汇总信息
        summary = {
            'total_issues': total_issues,
            'issues_by_type': {
                'error': issues_by_type.get('error', 0),
                'fatal': issues_by_type.get('fatal', 0),
                'warning': issues_by_type.get('warning', 0),
                'refactor': issues_by_type.get('refactor', 0),
                'convention': issues_by_type.get('convention', 0),
                'information': issues_by_type.get('information', 0),
            },
            'issues_by_code': top_issues_by_code,
            'top_files_by_issues': top_files_by_issues
        }

        return {
            'summary': summary,
            'files': files_data
        }

