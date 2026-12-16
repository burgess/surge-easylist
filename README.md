# Surge 去广告

在 Surge 模块中从 URL 安装并启用，使用规则模式。之前使用增强版的用户请移除旧订阅，原地址用户刷新模块即可。

```
https://raw.githubusercontent.com/burgess/surge-easylist/main/EasyList.sgmodule
```

## V6.7

保留 EasyList、EasyList China 等 18 个上游的域名和路径过滤。GitHub Actions 每天北京时间 04:23 计划运行，同步更新 domains.txt、path-hosts.txt 和 paths.list。Surge 每 24 小时检查这三项资源。原订阅地址不变，升级时请刷新模块本身。

- path-hosts.txt 仅用于路径预筛选，不会拦截整个域名，也不会加入解密列表。域名或其子域命中后才检查 URL 路径。首次升级请确认三项远程资源均成功下载。若路径规则不生效，先检查两份路径资源是否同步。
- 常规页面的六组原生替换共用一次 URL 匹配，保留处理顺序，额外跳过部分图片、音视频和安装包扩展名。
- 不使用 JavaScript，不生成自动 MITM 名单。保留 20 个自定义参数，统一为 host_01 至 host_20。每行填一个域名，例如 example.com，自动覆盖该域名、www.example.com 和更深层子域名，不匹配 notexample.com。若填写 www.example.com，则不覆盖 example.com。不要填写通配符、协议、路径或端口。不用的行保持 off.invalid。主机通过 %APPEND% 追加，不替换主配置。
- 20 个参数名称和默认值保持不变。升级后原有域名的解密范围将扩大到全部子域，包括可能存在的登录、支付等主机。若原来另填过 *.example.com，请保留 example.com 并将重复行改回 off.invalid。不要在公开仓库填写私人域名。
- 域名拦截无需 MITM。HTTPS 路径过滤及原生网页和播放器重写需对目标主机开启 MITM 并信任证书。模块不会开启系统开关或安装证书。
- 保留原生 Body Rewrite 的常见广告位隐藏和特定非直播 DPlayer 配置重写、TrafficJunky 广告位和外层占位隐藏及特定内联 adRolls 片头配置过滤。须开启 HTTP 重写。已移除脚本提供的大规模 CSS 选择器和额外播放器处理，部分站点的过滤效果可能变化。
- 仅转换无附加条件的整域和固定路径前缀，浏览器例外规则无法完全还原。可用 allow.txt 排除域名。使用 [Public Suffix List](https://publicsuffix.org/) 检查公共后缀。用 Python 3 和 curl 执行 `python3 -m unittest && python3 build.py`。

## 来源及许可

[sources.json](sources.json) 列出各列表作者项目、订阅与许可链接。输出按来源分段，每段由对应列表筛选、转换、去重和合并，采用各自的许可。The EasyList authors (https://easylist.to/)、The ABPindo authors、Liste FR 和 Liste AR 使用 [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)。RU AdList 为 CC BY 3.0，YousList 为 CC BY 4.0，AdGuard 和 ABPVN 按 GPLv3，EasyList Thailand 按 Apache 2.0。转换源码 build.py 按 GPLv3 提供。

V6.7 隐藏推荐列表中的独立视频广告卡片。另对匹配的插屏页将原有自动跳转等待时间设为零，保留站内目标和手动继续按钮。页面加载期间仍可能短暂显示空白。
