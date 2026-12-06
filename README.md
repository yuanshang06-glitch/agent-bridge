# agent-bridge

这个发行包提供本地代码交接的权限预检，检查工作区和额外目录是否与禁止访问名单互相包含。

## 安装和使用

下载并解压，把 `permission_plan.py` 和 `deny-paths.txt` 放在同一目录。需要 Python 3.9+，仅使用标准库。选择一个独立项目目录，运行：

```sh
python permission_plan.py --tier read --cwd ./example-project
```

可用 `--add-dir` 增加要校验的目录，也可通过 `--deny-file` 使用自己的本地名单。默认的私有目录用 `~` 表示，由 Python 根据当前账户展开。预检输出是对文件边界的描述。实际执行环境需要自行配置并验证文件权限。

[Happily Play 工具笔记](https://happilyplay.com/knowledge/agent-sandbox-security-test)
