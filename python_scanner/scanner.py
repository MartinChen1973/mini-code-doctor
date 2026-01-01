"""主扫描器 - 协调各模块执行扫描流程"""

import os
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any
import yaml
import git

from .file_discovery import FileDiscovery
from .static_analyzer import StaticAnalyzer
from .result_aggregator import ResultAggregator


class CodeScanner:
    """代码质量扫描器主类"""

    def __init__(
        self,
        project_path: Optional[str] = None,
        output_path: Optional[str] = None,
        exclude_patterns: Optional[list] = None,
        pylint_config: Optional[str] = None,
        top_n: int = 10
    ):
        """
        初始化扫描器

        Args:
            project_path: 项目根目录路径（默认当前目录）
            output_path: 输出文件路径（默认.temp/scan_results.yaml）
            exclude_patterns: 排除路径模式列表
            pylint_config: pylint配置文件路径
            top_n: Top N统计数量
        """
        if project_path is None:
            project_path = os.getcwd()

        self.project_path = Path(project_path).resolve()

        if output_path is None:
            output_path = self.project_path / '.temp' / 'scan_results.yaml'
        else:
            output_path = Path(output_path)

        self.output_path = output_path

        # 初始化各模块
        self.file_discovery = FileDiscovery(
            str(self.project_path),
            exclude_patterns=exclude_patterns
        )
        self.static_analyzer = StaticAnalyzer(
            str(self.project_path),
            pylint_config=pylint_config
        )
        self.result_aggregator = ResultAggregator(top_n=top_n)

    def scan(self) -> Dict[str, Any]:
        """
        执行完整的扫描流程

        Returns:
            扫描结果字典
        """
        import time
        start_time = time.time()

        # 1. 发现文件
        print("正在发现Git跟踪的Python文件...")
        try:
            python_files = self.file_discovery.get_tracked_python_files()
            print(f"发现 {len(python_files)} 个Python文件")
        except (ValueError, git.exc.GitCommandError) as e:
            return {
                'error': f'文件发现失败: {str(e)}'
            }

        if not python_files:
            return {
                'error': '未发现任何Python文件'
            }

        # 2. 分析文件
        print("正在分析文件...")
        file_results = []
        total_files = len(python_files)

        for i, file_path in enumerate(python_files, 1):
            print(f"分析中 [{i}/{total_files}]: {file_path}")
            result = self.static_analyzer.analyze_file(file_path)
            file_results.append(result)

        # 3. 聚合结果
        print("正在聚合结果...")
        aggregated = self.result_aggregator.aggregate(file_results)

        # 4. 构建最终结果
        scan_duration = time.time() - start_time

        final_result = {
            'scan_metadata': {
                'timestamp': datetime.utcnow().isoformat() + 'Z',
                'project_path': str(self.project_path),
                'total_files': len(python_files),
                'scan_duration_seconds': round(scan_duration, 2)
            },
            'summary': aggregated['summary'],
            'files': aggregated['files']
        }

        # 5. 保存结果
        self._save_results(final_result)

        print(f"扫描完成！结果已保存到: {self.output_path}")
        print(f"总问题数: {final_result['summary']['total_issues']}")

        return final_result

    def _save_results(self, results: Dict[str, Any]) -> None:
        """
        保存结果到YAML文件

        Args:
            results: 扫描结果字典
        """
        # 确保输出目录存在
        self.output_path.parent.mkdir(parents=True, exist_ok=True)

        # 写入YAML文件
        with open(self.output_path, 'w', encoding='utf-8') as f:
            yaml.dump(results, f, allow_unicode=True, default_flow_style=False, sort_keys=False)

    def clean_temp_files(self) -> None:
        """
        清理临时文件
        """
        if self.output_path.exists():
            self.output_path.unlink()
            print(f"已删除临时文件: {self.output_path}")


def main():
    """命令行入口"""
    import argparse

    parser = argparse.ArgumentParser(description='Mini Code Doctor - Python代码质量扫描工具')
    parser.add_argument(
        '--project-path',
        type=str,
        default=None,
        help='项目根目录路径（默认当前目录）'
    )
    parser.add_argument(
        '--output',
        type=str,
        default=None,
        help='输出文件路径（默认.temp/scan_results.yaml）'
    )
    parser.add_argument(
        '--exclude',
        type=str,
        nargs='+',
        default=None,
        help='排除路径模式（可多个）'
    )
    parser.add_argument(
        '--pylint-config',
        type=str,
        default=None,
        help='pylint配置文件路径（如.pylintrc）'
    )
    parser.add_argument(
        '--top-n',
        type=int,
        default=10,
        help='Top N统计数量（默认10）'
    )
    parser.add_argument(
        '--clean',
        action='store_true',
        help='清理临时文件'
    )

    args = parser.parse_args()

    scanner = CodeScanner(
        project_path=args.project_path,
        output_path=args.output,
        exclude_patterns=args.exclude,
        pylint_config=args.pylint_config,
        top_n=args.top_n
    )

    if args.clean:
        scanner.clean_temp_files()
    else:
        scanner.scan()


if __name__ == '__main__':
    main()

