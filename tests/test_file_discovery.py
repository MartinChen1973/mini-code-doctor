"""测试文件发现模块"""

import tempfile
from pathlib import Path
import subprocess
import pytest

from python_scanner.file_discovery import FileDiscovery


def create_test_git_repo(tmp_path):
    """创建测试用的Git仓库"""
    # 初始化Git仓库
    subprocess.run(['git', 'init'], cwd=tmp_path, check=True, capture_output=True)

    # 创建一些Python文件
    (tmp_path / 'test1.py').write_text('print("test1")')
    (tmp_path / 'test2.py').write_text('print("test2")')
    (tmp_path / 'subdir').mkdir()
    (tmp_path / 'subdir' / 'test3.py').write_text('print("test3")')

    # 创建非Python文件
    (tmp_path / 'readme.txt').write_text('Readme')

    # 创建应该被排除的文件
    (tmp_path / '__pycache__').mkdir()
    (tmp_path / '__pycache__' / 'test.pyc').write_text('cache')

    # 添加到Git
    subprocess.run(['git', 'add', '.'], cwd=tmp_path, check=True, capture_output=True)
    subprocess.run(['git', 'commit', '-m', 'Initial commit'], cwd=tmp_path, check=True, capture_output=True)

    return tmp_path


def test_file_discovery_basic():
    """测试基本的文件发现功能"""
    with tempfile.TemporaryDirectory() as tmpdir:
        repo_path = create_test_git_repo(Path(tmpdir))

        discovery = FileDiscovery(str(repo_path))
        files = discovery.get_tracked_python_files()

        # 应该找到3个Python文件
        assert len(files) == 3
        assert 'test1.py' in files
        assert 'test2.py' in files
        assert 'subdir/test3.py' in files or 'subdir\\test3.py' in files


def test_file_discovery_exclude():
    """测试排除模式"""
    with tempfile.TemporaryDirectory() as tmpdir:
        repo_path = create_test_git_repo(Path(tmpdir))

        # 创建测试文件
        (repo_path / 'test_exclude.py').write_text('print("exclude")')
        subprocess.run(['git', 'add', 'test_exclude.py'], cwd=repo_path, check=True, capture_output=True)
        subprocess.run(['git', 'commit', '-m', 'Add exclude'], cwd=repo_path, check=True, capture_output=True)

        discovery = FileDiscovery(str(repo_path), exclude_patterns=['test_exclude.py'])
        files = discovery.get_tracked_python_files()

        # test_exclude.py应该被排除
        assert 'test_exclude.py' not in files


def test_file_discovery_invalid_repo():
    """测试无效的Git仓库"""
    with tempfile.TemporaryDirectory() as tmpdir:
        discovery = FileDiscovery(str(tmpdir))

        with pytest.raises(ValueError, match="不是有效的Git仓库"):
            discovery.get_tracked_python_files()

