"""测试主扫描器"""

import tempfile
import subprocess
from pathlib import Path
import pytest

from python_scanner.scanner import CodeScanner


def create_test_git_repo(tmp_path):
    """创建测试用的Git仓库"""
    subprocess.run(['git', 'init'], cwd=tmp_path, check=True, capture_output=True)

    # 创建Python文件
    (tmp_path / 'test.py').write_text('print("test")\n')

    subprocess.run(['git', 'add', '.'], cwd=tmp_path, check=True, capture_output=True)
    subprocess.run(['git', 'commit', '-m', 'Initial'], cwd=tmp_path, check=True, capture_output=True)

    return tmp_path


def test_scanner_basic():
    """测试基本的扫描功能"""
    with tempfile.TemporaryDirectory() as tmpdir:
        repo_path = create_test_git_repo(Path(tmpdir))
        output_path = Path(tmpdir) / 'results.yaml'

        scanner = CodeScanner(
            project_path=str(repo_path),
            output_path=str(output_path)
        )

        result = scanner.scan()

        # 检查结果结构
        assert 'scan_metadata' in result
        assert 'summary' in result
        assert 'files' in result

        # 检查元数据
        metadata = result['scan_metadata']
        assert 'timestamp' in metadata
        assert 'project_path' in metadata
        assert 'total_files' in metadata
        assert 'scan_duration_seconds' in metadata

        # 检查汇总
        summary = result['summary']
        assert 'total_issues' in summary
        assert 'issues_by_type' in summary
        assert 'issues_by_code' in summary

        # 检查输出文件是否存在
        assert output_path.exists()


def test_scanner_invalid_repo():
    """测试无效的Git仓库"""
    with tempfile.TemporaryDirectory() as tmpdir:
        output_path = Path(tmpdir) / 'results.yaml'

        scanner = CodeScanner(
            project_path=str(tmpdir),
            output_path=str(output_path)
        )

        result = scanner.scan()

        # 应该返回错误
        assert 'error' in result


def test_scanner_clean_temp():
    """测试清理临时文件"""
    with tempfile.TemporaryDirectory() as tmpdir:
        repo_path = create_test_git_repo(Path(tmpdir))
        output_path = Path(tmpdir) / 'results.yaml'

        scanner = CodeScanner(
            project_path=str(repo_path),
            output_path=str(output_path)
        )

        # 先扫描生成文件
        scanner.scan()
        assert output_path.exists()

        # 清理
        scanner.clean_temp_files()
        assert not output_path.exists()

