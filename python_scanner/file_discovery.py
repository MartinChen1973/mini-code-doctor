"""文件发现模块 - 使用GitPython获取Git跟踪的Python文件"""

from pathlib import Path
from typing import List, Optional
import git


class FileDiscovery:
    """发现Git跟踪的Python文件"""

    def __init__(self, project_path: str, exclude_patterns: Optional[List[str]] = None):
        """
        初始化文件发现器

        Args:
            project_path: 项目根目录路径
            exclude_patterns: 排除路径模式列表（如 ['__pycache__', 'test_*.py']）
        """
        self.project_path = Path(project_path).resolve()
        self.exclude_patterns = exclude_patterns or [
            '__pycache__',
            '*.pyc',
            '.git',
            '.temp',
            '.specstory',
            'venv',
            'env',
            '.venv',
        ]

    def get_tracked_python_files(self) -> List[str]:
        """
        获取Git跟踪的所有Python文件

        Returns:
            Python文件路径列表（相对于项目根目录）

        Raises:
            git.exc.InvalidGitRepositoryError: 如果不是Git仓库
        """
        try:
            repo = git.Repo(self.project_path)
        except git.exc.InvalidGitRepositoryError as exc:
            raise ValueError(f"路径 {self.project_path} 不是有效的Git仓库") from exc

        python_files = []

        # 使用 git ls-files 获取所有跟踪的文件（包括暂存区的文件）
        try:
            # 获取所有跟踪的文件
            tracked_files = repo.git.ls_files().split('\n')
        except git.exc.GitCommandError:
            # 如果没有提交，尝试获取暂存区的文件
            tracked_files = repo.git.ls_files('--cached').split('\n')

        for file_path in tracked_files:
            file_path = file_path.strip()
            if not file_path:  # 跳过空行
                continue

            # 只处理.py文件
            if not file_path.endswith('.py'):
                continue

            # 检查是否应该排除
            if self._should_exclude(file_path):
                continue

            # 转换为绝对路径
            abs_path = self.project_path / file_path

            # 确保文件存在
            if abs_path.exists():
                # 返回相对路径
                python_files.append(file_path)

        return sorted(python_files)

    def _should_exclude(self, file_path: str) -> bool:
        """
        检查文件是否应该被排除

        Args:
            file_path: 文件路径

        Returns:
            如果应该排除返回True
        """
        path_parts = Path(file_path).parts

        for pattern in self.exclude_patterns:
            # 检查路径部分是否匹配
            for part in path_parts:
                if self._match_pattern(part, pattern):
                    return True

            # 检查完整路径是否匹配
            if self._match_pattern(file_path, pattern):
                return True

        return False

    def _match_pattern(self, text: str, pattern: str) -> bool:
        """
        简单的模式匹配（支持*通配符）

        Args:
            text: 要匹配的文本
            pattern: 模式（支持*）

        Returns:
            是否匹配
        """
        if '*' in pattern:
            # 简单的通配符匹配
            import fnmatch
            return fnmatch.fnmatch(text, pattern)
        else:
            return pattern in text

