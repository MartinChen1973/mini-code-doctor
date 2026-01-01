"""测试结果聚合模块"""

from python_scanner.result_aggregator import ResultAggregator


def test_result_aggregator_basic():
    """测试基本的结果聚合"""
    aggregator = ResultAggregator(top_n=5)

    file_results = [
        {
            'path': 'file1.py',
            'issues': [
                {'type': 'error', 'code': 'E0602', 'message': 'Error 1'},
                {'type': 'warning', 'code': 'W0101', 'message': 'Warning 1'},
            ],
            'stats': {
                'total_issues': 2,
                'issues_by_type': {'error': 1, 'warning': 1}
            }
        },
        {
            'path': 'file2.py',
            'issues': [
                {'type': 'convention', 'code': 'C0111', 'message': 'Convention 1'},
                {'type': 'refactor', 'code': 'R0913', 'message': 'Refactor 1'},
                {'type': 'refactor', 'code': 'R0913', 'message': 'Refactor 2'},
            ],
            'stats': {
                'total_issues': 3,
                'issues_by_type': {'convention': 1, 'refactor': 2}
            }
        }
    ]

    result = aggregator.aggregate(file_results)

    assert 'summary' in result
    assert 'files' in result

    summary = result['summary']
    assert summary['total_issues'] == 5
    assert summary['issues_by_type']['error'] == 1
    assert summary['issues_by_type']['warning'] == 1
    assert summary['issues_by_type']['convention'] == 1
    assert summary['issues_by_type']['refactor'] == 2

    # 检查问题代码统计
    assert 'E0602' in summary['issues_by_code']
    assert 'C0111' in summary['issues_by_code']
    assert summary['issues_by_code']['R0913'] == 2  # R0913出现2次

    # 检查Top文件
    assert len(summary['top_files_by_issues']) > 0
    assert summary['top_files_by_issues'][0]['path'] == 'file2.py'  # 问题更多


def test_result_aggregator_with_errors():
    """测试包含错误的文件结果"""
    aggregator = ResultAggregator()

    file_results = [
        {
            'path': 'file1.py',
            'issues': [{'type': 'error', 'code': 'E0602'}],
            'stats': {'total_issues': 1, 'issues_by_type': {'error': 1}}
        },
        {
            'path': 'file2.py',
            'error': '分析失败',
            'issues': [],
            'stats': {'total_issues': 0, 'issues_by_type': {}}
        }
    ]

    result = aggregator.aggregate(file_results)

    # 应该包含两个文件
    assert len(result['files']) == 2

    # 第二个文件应该有错误信息
    file2 = next(f for f in result['files'] if f['path'] == 'file2.py')
    assert 'error' in file2

    # 统计应该只计算第一个文件
    assert result['summary']['total_issues'] == 1

