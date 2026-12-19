# 生物知识库

由个人生物笔记生成的公开阅读网站，基于 Quartz 和 GitHub Pages。
目前包含分子与细胞、遗传与进化、稳态与调节、生物与环境、生物技术与工程，以及相关知识关系白板。
网站提供全文搜索、反向链接、关系图、公式、流程图和白板。

## 内容与更新

Obsidian 中的生物目录是内容主本，`content/` 是发布副本。
导出脚本只读取生物目录，复制配图，保留知识链接，并把现有 Dataview 查询转成普通表格。
表格随每次导出重新生成；网站不运行 Obsidian 插件。

本机更新：

```powershell
./tools/publish.ps1
```

首次在其他电脑上设置时：

```powershell
python -m pip install PyYAML
npm ci
npx quartz plugin install
./tools/publish.ps1 -Source "你的生物笔记目录"
```

推送到 `main` 后，GitHub Actions 构建并部署网站。
本地笔记修改后需运行发布命令。
导出脚本遇到未支持的 Dataview 查询会停止，避免发布时遗漏内容。

## 开发与检查

```powershell
python tools/export_notes.py --source "你的生物笔记目录"
npx quartz build
python tools/check_site.py
npx quartz build --serve
```

本项目保留 Quartz 的 MIT 许可证与原有开源代码版权说明；笔记、配图的权利归各自权利人所有。
