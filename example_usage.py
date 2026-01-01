"""示例：如何使用Mini Code Doctor扫描代码"""

from python_scanner.scanner import CodeScanner

# 基本使用
if __name__ == '__main__':
    # 创建扫描器实例
    scanner = CodeScanner(
        project_path='.',  # 当前目录
        output_path='.temp/scan_results.yaml'
    )

    # 执行扫描
    print("开始扫描...")
    results = scanner.scan()

    if 'error' in results:
        print(f"扫描失败: {results['error']}")
    else:
        print("\n扫描完成！")
        print(f"扫描了 {results['scan_metadata']['total_files']} 个文件")
        print(f"发现 {results['summary']['total_issues']} 个问题")
        print(f"\n问题类型分布:")
        for issue_type, count in results['summary']['issues_by_type'].items():
            if count > 0:
                print(f"  {issue_type}: {count}")

        print(f"\n结果已保存到: .temp/scan_results.yaml")

