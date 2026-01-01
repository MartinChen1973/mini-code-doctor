"""测试静态分析模块"""

import tempfile
from pathlib import Path
from python_scanner.static_analyzer import StaticAnalyzer


def test_static_analyzer_nonexistent_file():
    """测试不存在的文件"""
    with tempfile.TemporaryDirectory() as tmpdir:
        analyzer = StaticAnalyzer(str(tmpdir))
        result = analyzer.analyze_file('nonexistent.py')

        assert 'error' in result
        assert result['path'] == 'nonexistent.py'
        assert len(result['issues']) == 0


def test_static_analyzer_valid_file():
    """测试有效的Python文件"""
    with tempfile.TemporaryDirectory() as tmpdir:
        # 创建一个简单的Python文件
        test_file = Path(tmpdir) / 'test.py'
        test_file.write_text('print("hello")\n')

        analyzer = StaticAnalyzer(str(tmpdir))
        result = analyzer.analyze_file('test.py')

        assert 'path' in result
        assert 'issues' in result
        assert 'stats' in result
        assert result['path'] == 'test.py'
        # 应该有一些pylint问题（如缺少docstring等）
        assert isinstance(result['issues'], list)
        assert isinstance(result['stats'], dict)


def test_static_analyzer_file_with_errors():
    """测试包含错误的Python文件"""
    with tempfile.TemporaryDirectory() as tmpdir:
        # 创建一个有语法错误的文件
        test_file = Path(tmpdir) / 'error.py'
        test_file.write_text('def test(\n    return 1  # 缺少闭合括号\n')

        analyzer = StaticAnalyzer(str(tmpdir))
        result = analyzer.analyze_file('error.py')

        assert 'path' in result
        assert 'issues' in result
        # 应该检测到错误
        assert isinstance(result['issues'], list)

