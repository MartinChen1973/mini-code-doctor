"""静态分析模块 - 使用pylint分析Python文件"""

import json
import subprocess
import sys
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple


class StaticAnalyzer:
    """使用pylint进行静态代码分析"""

    # pylint问题类型映射
    TYPE_MAPPING = {
        'error': 'error',      # E
        'fatal': 'fatal',      # F
        'warning': 'warning',  # W
        'refactor': 'refactor', # R
        'convention': 'convention', # C
        'information': 'information', # I
    }

    # 初始化静态分析器，设置项目路径和pylint配置
    def __init__(self, project_path: str, pylint_config: Optional[str] = None):
        """
        初始化静态分析器

        Args:
            project_path: 项目根目录路径
            pylint_config: pylint配置文件路径（可选，如.pylintrc）
        """
        self.project_path = Path(project_path).resolve()
        self.pylint_config = pylint_config

    def _validate_file(self, file_path: str) -> Tuple[Optional[Path], Optional[Dict[str, Any]]]:
        """
        验证文件是否存在

        Args:
            file_path: 文件路径（相对于项目根目录）

        Returns:
            (绝对路径, 错误结果) 元组，如果文件不存在则返回 (None, 错误字典)
        """
        abs_file_path = self.project_path / file_path

        if not abs_file_path.exists():
            error_result = {
                'path': file_path,
                'issues': [],
                'error': f'🚨 文件不存在: 相对路径={file_path}, 绝对路径={abs_file_path}, 项目根目录={self.project_path}'
            }
            return None, error_result

        return abs_file_path, None

    def _build_pylint_command(self, abs_file_path: Path) -> List[str]:
        """
        构建pylint命令

        Args:
            abs_file_path: 文件的绝对路径

        Returns:
            pylint命令列表
        """
        cmd = [
            sys.executable, '-m', 'pylint',
            '--output-format=json',
            '--reports=no',  # 不显示报告
            str(abs_file_path)
        ]

        # 如果有配置文件，添加配置选项
        if self.pylint_config:
            config_path = self.project_path / self.pylint_config
            if config_path.exists():
                cmd.extend(['--rcfile', str(config_path)])

        return cmd

    def _run_pylint_subprocess(self, cmd: List[str]) -> subprocess.CompletedProcess:
        """
        运行pylint子进程

        Args:
            cmd: pylint命令列表

        Returns:
            subprocess执行结果
        """
        return subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            cwd=str(self.project_path),
            timeout=60,  # 60秒超时
            check=False  # 不抛出异常，手动处理错误
        )

    def _check_pylint_result(self, result: subprocess.CompletedProcess, 
                            file_path: str, cmd: List[str]) -> Optional[Dict[str, Any]]:
        """
        检查pylint执行结果

        Args:
            result: subprocess执行结果
            file_path: 文件路径
            cmd: 执行的命令

        Returns:
            如果执行失败则返回错误字典，否则返回None
        """
        # pylint返回1表示有代码问题，这是正常的
        if result.returncode != 0 and result.returncode != 1:
            stderr_preview = result.stderr[:200] if result.stderr else '(无stderr输出)'
            return {
                'path': file_path,
                'issues': [],
                'error': f'🚨 pylint执行失败: 返回码={result.returncode}, 命令={" ".join(cmd)}, 工作目录={self.project_path}, stderr预览={stderr_preview}'
            }
        return None

    def _determine_issue_type(self, issue: Dict[str, Any]) -> str:
        """
        根据message-id或type字段确定问题类型

        Args:
            issue: pylint输出的issue字典

        Returns:
            问题类型字符串
        """
        # 从message-id判断问题类型（E/F/W/R/C/I）
        message_id = issue.get('message-id', '')
        if message_id.startswith('E'):
            return 'error'
        elif message_id.startswith('F'):
            return 'fatal'
        elif message_id.startswith('W'):
            return 'warning'
        elif message_id.startswith('R'):
            return 'refactor'
        elif message_id.startswith('C'):
            return 'convention'
        elif message_id.startswith('I'):
            return 'information'

        # 如果没有message-id或无法识别，使用type字段
        pylint_type = issue.get('type', '')
        if pylint_type == 'convention':
            return 'convention'
        elif pylint_type == 'refactor':
            return 'refactor'
        elif pylint_type == 'warning':
            return 'warning'
        elif pylint_type == 'error':
            return 'error'
        elif pylint_type == 'fatal':
            return 'fatal'
        else:
            return 'information'

    def _parse_pylint_output(self, stdout: str, file_path: str, 
                            cmd: List[str], returncode: int) -> Tuple[List[Dict[str, Any]], Optional[Dict[str, Any]]]:
        """
        解析pylint的JSON输出

        Args:
            stdout: pylint的标准输出
            file_path: 文件路径
            cmd: 执行的命令
            returncode: 返回码

        Returns:
            (问题列表, 错误结果) 元组，如果解析失败则返回 ([], 错误字典)
        """
        issues = []
        if not stdout:
            return issues, None

        try:
            # pylint的JSON输出是一个JSON数组
            output_text = stdout.strip()
            if not output_text:
                return issues, None

            # 尝试解析为JSON数组
            issue_list = json.loads(output_text)
            if not isinstance(issue_list, list):
                issue_list = [issue_list]

            for issue in issue_list:
                # 跳过非消息类型（如"module"）
                if issue.get('type') == 'module':
                    continue

                issue_type = self._determine_issue_type(issue)
                message_id = issue.get('message-id', '')

                issues.append({
                    'type': issue_type,
                    'code': message_id,
                    'message': issue.get('message', ''),
                    'line': issue.get('line', 0),
                    'column': issue.get('column', 0),
                    'symbol': issue.get('symbol', ''),
                    'module': issue.get('module', ''),
                })

            return issues, None

        except json.JSONDecodeError as e:
            output_preview = (stdout.strip()[:300] if stdout and stdout.strip() else '(无输出)')
            error_pos = e.pos if hasattr(e, 'pos') and e.pos is not None else '未知'
            error_result = {
                'path': file_path,
                'issues': [],
                'error': f'🚨 解析pylint输出失败: 异常={str(e)}, JSON解析位置={error_pos}, 输出长度={len(stdout) if stdout else 0}, 输出预览={output_preview}, 命令={" ".join(cmd)}, 返回码={returncode}'
            }
            return [], error_result

    def _calculate_statistics(self, issues: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        计算统计信息

        Args:
            issues: 问题列表

        Returns:
            统计信息字典
        """
        issues_by_type = {}
        for issue in issues:
            issue_type = issue['type']
            issues_by_type[issue_type] = issues_by_type.get(issue_type, 0) + 1

        return {
            'total_issues': len(issues),
            'issues_by_type': issues_by_type
        }

    # 分析单个Python文件并返回问题列表
    def analyze_file(self, file_path: str) -> Dict[str, Any]:
        """
        分析单个Python文件

        Args:
            file_path: 文件路径（相对于项目根目录）

        Returns:
            包含问题和统计信息的字典
        """
        # 验证文件是否存在
        abs_file_path, error_result = self._validate_file(file_path)
        if error_result:
            return error_result

        # 构建pylint命令（在try块外定义，以便异常处理中可访问）
        cmd = self._build_pylint_command(abs_file_path)

        try:
            # 运行pylint
            result = self._run_pylint_subprocess(cmd)

            # 先尝试解析JSON输出（即使返回码不是0或1，也可能有有效输出）
            issues, parse_error = self._parse_pylint_output(
                result.stdout, file_path, cmd, result.returncode
            )
            
            # 如果解析成功，继续处理（即使返回码异常）
            if parse_error is None:
                # 计算统计信息
                stats = self._calculate_statistics(issues)
                return {
                    'path': file_path,
                    'issues': issues,
                    'stats': stats
                }
            
            # 如果解析失败，检查返回码是否异常
            # pylint返回0或1是正常的（0=无问题，1=有问题）
            # 如果返回码异常且无法解析输出，才认为是执行失败
            if result.returncode != 0 and result.returncode != 1:
                error_result = self._check_pylint_result(result, file_path, cmd)
                if error_result:
                    return error_result
            
            # 如果返回码正常但解析失败，返回解析错误
            return parse_error

        except subprocess.TimeoutExpired as e:
            timeout_seconds = e.timeout if hasattr(e, 'timeout') else 60
            return {
                'path': file_path,
                'issues': [],
                'error': f'⏱️ pylint分析超时: 超时时间={timeout_seconds}秒, 文件={file_path}, 命令={" ".join(cmd)}, 工作目录={self.project_path}'
            }
        except (subprocess.SubprocessError, OSError) as e:
            error_type = type(e).__name__
            return {
                'path': file_path,
                'issues': [],
                'error': f'🚨 分析失败: 异常类型={error_type}, 异常信息={str(e)}, 文件={file_path}, 命令={" ".join(cmd)}, 工作目录={self.project_path}, Python解释器={sys.executable}'
            }

    # 批量分析多个Python文件
    def analyze_files(self, file_paths: List[str]) -> List[Dict[str, Any]]:
        """
        批量分析多个文件

        Args:
            file_paths: 文件路径列表

        Returns:
            分析结果列表
        """
        results = []
        for file_path in file_paths:
            result = self.analyze_file(file_path)
            results.append(result)
        return results

