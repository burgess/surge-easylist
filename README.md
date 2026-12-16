# Surge 去广告

在 Surge 模块中从 URL 安装并启用，使用规则模式。之前使用增强版的用户请移除旧订阅，原地址用户刷新模块即可。

```
https://raw.githubusercontent.com/burgess/surge-easylist/main/EasyList.sgmodule
```

## V6

保留 EasyList、EasyList China 等 18 个上游的域名和路径过滤。GitHub Actions 每天北京时间 04:23 计划运行，仅更新 domains.txt 和 paths.list。Surge 每 24 小时检查这两项资源。原订阅地址不变，升级时请刷新模块本身。

- 模块不使用 JavaScript，不添加 MITM 主机或排除项，已移除 extra_mitm 参数。之前单独设置的主机仍由主配置或其他模块控制。
- 域名过滤无需解密。HTTPS 路径过滤、原生 CSS 隐藏和播放器重写需要 Surge 已能解密对应网页。若之前仅通过 extra_mitm 指定主机，升级后请按需在 Surge 的 MITM 主机名列表中单独添加。请勿在公开仓库填写私人域名。
- 保留原生 Body Rewrite 的常见广告位隐藏和特定非直播 DPlayer 配置重写。须开启 HTTP 重写。已移除脚本提供的大规模 CSS 选择器和额外播放器处理，部分站点的过滤效果可能变化。
- 仅转换无附加条件的整域和固定路径前缀，浏览器例外规则无法完全还原。可用 allow.txt 排除域名。使用 [Public Suffix List](https://publicsuffix.org/) 检查公共后缀。用 Python 3 和 curl 执行 `python3 -m unittest && python3 build.py`。

## 来源及许可

[sources.json](sources.json) 列出各列表作者项目、订阅与许可链接。输出按来源分段，每段由对应列表筛选、转换、去重和合并，采用各自的许可。The EasyList authors (https://easylist.to/)、The ABPindo authors、Liste FR 和 Liste AR 使用 [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)。RU AdList 为 CC BY 3.0，YousList 为 CC BY 4.0，AdGuard 和 ABPVN 按 GPLv3，EasyList Thailand 按 Apache 2.0。转换源码 build.py 按 GPLv3 提供。
